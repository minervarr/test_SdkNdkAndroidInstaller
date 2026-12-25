# test-android-sdk-installer: checks of the Android SDK/NDK installer (python, standard library only).
# The program lives in a SIBLING repository (src-android-sdk-installer); the manual in doc-android-sdk-installer.
# The original repository had NO ctest tests. Tests here: compile check, the GUI program's own `--self-test`
# (documented in its header: parser checks, no GTK needed) and --help of both programs. Nothing downloads anything.
#
#   cmake -S test-android-sdk-installer -B build && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.22)
project(sdkndkinstaller_tests VERSION 1.0.0 LANGUAGES NONE)

set(SNI_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src-android-sdk-installer" CACHE PATH
    "Path of the installer program repository (src-android-sdk-installer)")
set(SNI_DOC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../doc-android-sdk-installer" CACHE PATH
    "Path of the installer documentation repository (doc-android-sdk-installer)")
get_filename_component(SNI_SRC_DIR "${SNI_SRC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
get_filename_component(SNI_DOC_DIR "${SNI_DOC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
if(NOT EXISTS "${SNI_SRC_DIR}/android_sdk_setup.py" OR NOT EXISTS "${SNI_SRC_DIR}/android_sdk_gui.py")
  message(FATAL_ERROR
    "test-android-sdk-installer: the program (src-android-sdk-installer) was not found at '${SNI_SRC_DIR}'.\n"
    "Clone/place src-android-sdk-installer next to test-android-sdk-installer, or pass -DSNI_SRC_DIR=/path/to/src-android-sdk-installer.")
endif()
if(NOT EXISTS "${SNI_DOC_DIR}/docs/manual")
  message(STATUS "test-android-sdk-installer: doc-android-sdk-installer not found at '${SNI_DOC_DIR}' (no test needs it).")
endif()

find_package(Python3 REQUIRED COMPONENTS Interpreter)
enable_testing()

add_test(NAME sdk_installer_compile
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/compile_check.py "${SNI_SRC_DIR}")
add_test(NAME sdk_installer_gui_self_test
         COMMAND ${Python3_EXECUTABLE} -B "${SNI_SRC_DIR}/android_sdk_gui.py" --self-test)
add_test(NAME sdk_installer_cli_help
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/cli_check.py "${SNI_SRC_DIR}")
