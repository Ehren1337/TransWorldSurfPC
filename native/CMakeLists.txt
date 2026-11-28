cmake_minimum_required(VERSION 3.24)
project(transworldsurf_native LANGUAGES C CXX)
get_filename_component(GAME_ROOT "${CMAKE_CURRENT_SOURCE_DIR}/.." ABSOLUTE)
if(NOT DEFINED TEMP_RECOMP_DIR)
    if(DEFINED ENV{TEMP_RECOMP_SDK} AND NOT "$ENV{TEMP_RECOMP_SDK}" STREQUAL "")
        set(default_sdk "$ENV{TEMP_RECOMP_SDK}")
    else()
        foreach(candidate "${GAME_ROOT}/vendor/temp-recomp" "${GAME_ROOT}/../temp-recomp")
            set(runtime_entry "${candidate}/cmake/NativeXboxRuntime.cmake")
            if(EXISTS "${runtime_entry}")
                file(STRINGS "${runtime_entry}" shared_layout
                    REGEX "^# Build-kit source layout: shared SDK" LIMIT_COUNT 1)
                if(shared_layout)
                    set(default_sdk "${candidate}")
                    break()
                endif()
            endif()
        endforeach()
        if(NOT DEFINED default_sdk)
            message(FATAL_ERROR "A shared temp-recomp SDK is required. Set TEMP_RECOMP_DIR or TEMP_RECOMP_SDK to a complete SDK.")
        endif()
    endif()
    set(TEMP_RECOMP_DIR "${default_sdk}" CACHE PATH "Shared native runtime")
endif()
include("${TEMP_RECOMP_DIR}/cmake/NativeXboxRuntime.cmake")
include("${TEMP_RECOMP_DIR}/cmake/KeyboardPad.cmake")
temp_add_native_xbox_game(transworldsurf_retail
    XBE "${GAME_ROOT}/assets/retail/default.xbe"
    CONFIG "${GAME_ROOT}/config/retail/game.toml"
    GENERATED "${GAME_ROOT}/build/retail/generated"
    OUTPUT_DIRECTORY "${GAME_ROOT}/build/retail/Release"
    HOST_SOURCES "${CMAKE_CURRENT_SOURCE_DIR}/game_info.cpp" "${CMAKE_CURRENT_SOURCE_DIR}/frame_rate.cpp")
set_property(SOURCE "${CMAKE_CURRENT_SOURCE_DIR}/game_info.cpp" APPEND PROPERTY
    INCLUDE_DIRECTORIES "${TEMP_RECOMP_DIR}/src/input")
target_link_libraries(transworldsurf_retail PRIVATE "$<LINK_ONLY:temp-recomp::keyboard_pad>")
file(MAKE_DIRECTORY "${GAME_ROOT}/build/retail/Release")
configure_file("${GAME_ROOT}/config/keyboard.ini"
    "${GAME_ROOT}/build/retail/Release/keyboard.ini" COPYONLY)
