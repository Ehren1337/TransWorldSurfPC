// Title-side PC setting for the retail game's existing fastmode option.
// Original code still selects its one-blank wait and computes the1/FPS timestep.
#include "cpu/x86_context.h"
#include "kernel/memory.h"
#include <array>
#include <cstdlib>
#include <cstring>
#include <mutex>
#include <stdexcept>
#include <string_view>

int TransWorldSurfFrameRate() {
    static const int selected=[] {
        const char*text=std::getenv("TRANSWORLD_SURF_FPS");
        const std::string_view value=text?text:"";
        if(value.empty()||value=="60")return 60;
        if(value=="30")return 30;
        throw std::invalid_argument("TRANSWORLD_SURF_FPS must be30 or60");
    }();
    return selected;
}

void TransWorldSurfFrameRateOption(X86Context&ctx,uint8_t*base) {
    if(TransWorldSurfFrameRate()==30)return;
    if(!base||base!=mem::Base())throw std::invalid_argument("Surf frame-rate option requires the loaded guest image");
    static std::once_flag ready;
    static uint32_t option=0;
    std::call_once(ready,[&] {
        const uint32_t at=mem::AllocSystem(16);
        if(!at)throw std::runtime_error("Cannot allocate Surf frame-rate setting");
        // Reviewed original option: count,[argument pointers],argument text.
        const std::array<uint32_t,4>record={1,at+8,at+12,0x00003036}; // "60\0"
        std::memcpy(base+at,record.data(),sizeof(record));
        option=at;
    });
    ctx.eax=option;
}
