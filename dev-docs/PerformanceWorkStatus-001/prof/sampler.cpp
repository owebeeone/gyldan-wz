// sampler.exe <pid> <tid> <interval_ms> <out.txt> <ready-file>
// Suspends one thread of another process every interval, walks its stack (inline frames
// included), resumes it, and writes one collapsed stack per sample: root;...;leaf
// The target does not run while it is suspended, so the sampling overhead stretches wall
// time but does not change where samples land.
#include <windows.h>
#include <dbghelp.h>
#include <timeapi.h>
#include <cstdio>
#include <cstdlib>
#include <map>
#include <string>
#include <utility>
#include <vector>
#pragma comment(lib, "dbghelp.lib")
#pragma comment(lib, "winmm.lib")

namespace {
HANDLE g_proc;

std::string module_of(DWORD64 address) {
    IMAGEHLP_MODULE64 info{};
    info.SizeOfStruct = sizeof(info);
    if (SymGetModuleInfo64(g_proc, address, &info)) {
        char buffer[400];
        std::snprintf(buffer, sizeof(buffer), "%s+0x%llx", info.ModuleName,
                      static_cast<unsigned long long>(address - info.BaseOfImage));
        return buffer;
    }
    char buffer[64];
    std::snprintf(buffer, sizeof(buffer), "?+0x%llx", static_cast<unsigned long long>(address));
    return buffer;
}

std::string name_of(DWORD64 address, DWORD inline_context) {
    alignas(SYMBOL_INFO) char storage[sizeof(SYMBOL_INFO) + 4096];
    auto *symbol = reinterpret_cast<SYMBOL_INFO *>(storage);
    symbol->SizeOfStruct = sizeof(SYMBOL_INFO);
    symbol->MaxNameLen = 4000;
    DWORD64 displacement = 0;
    BOOL ok = FALSE;
    if (inline_context != 0) {
        ok = SymFromInlineContext(g_proc, address, inline_context, &displacement, symbol);
    }
    if (!ok) {
        ok = SymFromAddr(g_proc, address, &displacement, symbol);
    }
    std::string name = ok ? std::string(symbol->Name, symbol->NameLen) : module_of(address);
    // MSVC replaces decorated names over 4096 characters with a hash; keep the source line so
    // the frame can be named from the code.
    if (name.rfind("??@", 0) == 0) {
        IMAGEHLP_LINE64 line{};
        line.SizeOfStruct = sizeof(line);
        DWORD line_displacement = 0;
        const BOOL got =
            inline_context != 0
                ? SymGetLineFromInlineContext(g_proc, address, inline_context, 0,
                                              &line_displacement, &line)
                : SymGetLineFromAddr64(g_proc, address, &line_displacement, &line);
        if (got) {
            name += " @";
            name += line.FileName;
            name += ':';
            name += std::to_string(line.LineNumber);
        }
    }
    for (auto &c : name) {
        if (c == ';' || c == '\n' || c == '\r') {
            c = ' ';
        }
    }
    return name;
}
} // namespace

int main(int argc, char **argv) {
    // Sampling stops when the done file appears; symbols are resolved while the target is
    // still alive, so the driver waits for this process before it exits.
    if (argc != 7) {
        std::fprintf(stderr, "usage: sampler pid tid interval_ms out ready done\n");
        return 2;
    }
    const char *done = argv[6];
    const DWORD pid = std::strtoul(argv[1], nullptr, 10);
    const DWORD tid = std::strtoul(argv[2], nullptr, 10);
    const DWORD interval = std::strtoul(argv[3], nullptr, 10);
    g_proc = OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_VM_READ | SYNCHRONIZE, FALSE, pid);
    HANDLE thread = OpenThread(THREAD_SUSPEND_RESUME | THREAD_GET_CONTEXT |
                                   THREAD_QUERY_INFORMATION | SYNCHRONIZE,
                               FALSE, tid);
    if (g_proc == nullptr || thread == nullptr) {
        std::fprintf(stderr, "open failed: %lu\n", GetLastError());
        return 3;
    }
    SymSetOptions(SYMOPT_UNDNAME | SYMOPT_DEFERRED_LOADS | SYMOPT_FAIL_CRITICAL_ERRORS |
                  SYMOPT_NO_PROMPTS | SYMOPT_LOAD_LINES);
    if (!SymInitialize(g_proc, nullptr, TRUE)) {
        std::fprintf(stderr, "SymInitialize failed: %lu\n", GetLastError());
        return 4;
    }
    timeBeginPeriod(1);
    using Frame = std::pair<DWORD64, DWORD>;
    std::vector<std::vector<Frame>> samples;
    samples.reserve(1 << 16);
    if (FILE *ready = std::fopen(argv[5], "w")) {
        std::fclose(ready);
    }
    unsigned long long failures = 0;
    while (WaitForSingleObject(thread, 0) == WAIT_TIMEOUT &&
           GetFileAttributesA(done) == INVALID_FILE_ATTRIBUTES) {
        Sleep(interval);
        // Modules the target loads after attach need their unwind tables and symbols.
        if (samples.size() % 64 == 0) {
            SymRefreshModuleList(g_proc);
        }
        if (SuspendThread(thread) == static_cast<DWORD>(-1)) {
            break;
        }
        CONTEXT context{};
        context.ContextFlags = CONTEXT_FULL;
        std::vector<Frame> stack;
        if (GetThreadContext(thread, &context)) {
            STACKFRAME_EX frame{};
            frame.StackFrameSize = sizeof(frame);
            frame.AddrPC.Offset = context.Rip;
            frame.AddrPC.Mode = AddrModeFlat;
            frame.AddrFrame.Offset = context.Rbp;
            frame.AddrFrame.Mode = AddrModeFlat;
            frame.AddrStack.Offset = context.Rsp;
            frame.AddrStack.Mode = AddrModeFlat;
            for (int depth = 0; depth < 512; ++depth) {
                if (!StackWalkEx(IMAGE_FILE_MACHINE_AMD64, g_proc, thread, &frame, &context,
                                 nullptr, SymFunctionTableAccess64, SymGetModuleBase64, nullptr,
                                 SYM_STKWALK_DEFAULT)) {
                    break;
                }
                if (frame.AddrPC.Offset == 0) {
                    break;
                }
                stack.emplace_back(frame.AddrPC.Offset, frame.InlineFrameContext);
            }
        } else {
            ++failures;
        }
        ResumeThread(thread);
        if (!stack.empty()) {
            samples.push_back(std::move(stack));
        }
    }
    timeEndPeriod(1);
    SymRefreshModuleList(g_proc);
    std::map<Frame, std::string> names;
    FILE *out = std::fopen(argv[4], "w");
    if (out == nullptr) {
        return 5;
    }
    for (const auto &stack : samples) {
        std::string line;
        for (auto at = stack.rbegin(); at != stack.rend(); ++at) {
            auto found = names.find(*at);
            if (found == names.end()) {
                found = names.emplace(*at, name_of(at->first, at->second)).first;
            }
            if (!line.empty()) {
                line += ';';
            }
            line += found->second;
        }
        std::fprintf(out, "%s\n", line.c_str());
    }
    std::fclose(out);
    std::fprintf(stderr, "samples=%zu failures=%llu distinct_frames=%zu\n", samples.size(),
                 failures, names.size());
    SymCleanup(g_proc);
    return 0;
}
