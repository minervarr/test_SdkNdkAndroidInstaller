# test_AndroidSdkInstaller: checks of the Android SDK/NDK installer (python, standard library only).
# The CORE lives in a SIBLING repository (src_AndroidSdkInstaller: android_sdk_core.py, no UI); the CLI and the GTK
# window are developer front ends in tools/ of THIS repo; the manual is in doc_AndroidSdkInstaller.
# The original repository had NO ctest tests. Tests here: compile check, the GUI program's own `--self-test`
# (documented in its header: parser checks, no GTK needed) and --help of both programs. Nothing downloads anything.
#
#   cmake -S test_AndroidSdkInstaller -B build && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.22)
project(sdkndkinstaller_tests VERSION 1.0.0 LANGUAGES NONE)

set(SNI_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src_AndroidSdkInstaller" CACHE PATH
    "Path of the installer program repository (src_AndroidSdkInstaller)")
set(SNI_DOC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../doc_AndroidSdkInstaller" CACHE PATH
    "Path of the installer documentation repository (doc_AndroidSdkInstaller)")
get_filename_component(SNI_SRC_DIR "${SNI_SRC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
get_filename_component(SNI_DOC_DIR "${SNI_DOC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
if(NOT EXISTS "${SNI_SRC_DIR}/android_sdk_core.py")
  message(FATAL_ERROR
    "test_AndroidSdkInstaller: the program (src_AndroidSdkInstaller) was not found at '${SNI_SRC_DIR}'.\n"
    "Clone/place src_AndroidSdkInstaller next to test_AndroidSdkInstaller, or pass -DSNI_SRC_DIR=/path/to/src_AndroidSdkInstaller.")
endif()
if(NOT EXISTS "${SNI_DOC_DIR}/docs/manual")
  message(STATUS "test_AndroidSdkInstaller: doc_AndroidSdkInstaller not found at '${SNI_DOC_DIR}' (no test needs it).")
endif()

find_package(Python3 REQUIRED COMPONENTS Interpreter)
enable_testing()

set(SNI_TOOLS "${CMAKE_CURRENT_SOURCE_DIR}/tools")
add_test(NAME sdk_installer_compile
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/compile_check.py "${SNI_SRC_DIR}" "${SNI_TOOLS}")
add_test(NAME sdk_installer_core
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/core_check.py "${SNI_SRC_DIR}")
add_test(NAME sdk_installer_gui_self_test
         COMMAND ${Python3_EXECUTABLE} -B "${SNI_TOOLS}/android_sdk_gui.py" --self-test)
add_test(NAME sdk_installer_cli_help
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/cli_check.py "${SNI_SRC_DIR}" "${SNI_TOOLS}")
