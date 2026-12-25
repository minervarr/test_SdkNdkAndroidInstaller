# test_SdkNdkAndroidInstaller: checks of the Android SDK/NDK installer (python, standard library only).
# The program lives in a SIBLING repository (src_SdkNdkAndroidInstaller); the manual in doc_SdkNdkAndroidInstaller.
# The original repository had NO ctest tests. Tests here: compile check, the GUI program's own `--self-test`
# (documented in its header: parser checks, no GTK needed) and --help of both programs. Nothing downloads anything.
#
#   cmake -S test_SdkNdkAndroidInstaller -B build && ctest --test-dir build --output-on-failure
cmake_minimum_required(VERSION 3.22)
project(sdkndkinstaller_tests VERSION 1.0.0 LANGUAGES NONE)

set(SNI_SRC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../src_SdkNdkAndroidInstaller" CACHE PATH
    "Path of the installer program repository (src_SdkNdkAndroidInstaller)")
set(SNI_DOC_DIR "${CMAKE_CURRENT_SOURCE_DIR}/../doc_SdkNdkAndroidInstaller" CACHE PATH
    "Path of the installer documentation repository (doc_SdkNdkAndroidInstaller)")
get_filename_component(SNI_SRC_DIR "${SNI_SRC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
get_filename_component(SNI_DOC_DIR "${SNI_DOC_DIR}" ABSOLUTE BASE_DIR "${CMAKE_BINARY_DIR}")
if(NOT EXISTS "${SNI_SRC_DIR}/android_sdk_setup.py" OR NOT EXISTS "${SNI_SRC_DIR}/android_sdk_gui.py")
  message(FATAL_ERROR
    "test_SdkNdkAndroidInstaller: the program (src_SdkNdkAndroidInstaller) was not found at '${SNI_SRC_DIR}'.\n"
    "Clone/place src_SdkNdkAndroidInstaller next to test_SdkNdkAndroidInstaller, or pass -DSNI_SRC_DIR=/path/to/src_SdkNdkAndroidInstaller.")
endif()
if(NOT EXISTS "${SNI_DOC_DIR}/docs/manual")
  message(STATUS "test_SdkNdkAndroidInstaller: doc_SdkNdkAndroidInstaller not found at '${SNI_DOC_DIR}' (no test needs it).")
endif()

find_package(Python3 REQUIRED COMPONENTS Interpreter)
enable_testing()

add_test(NAME sdk_installer_compile
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/compile_check.py "${SNI_SRC_DIR}")
add_test(NAME sdk_installer_gui_self_test
         COMMAND ${Python3_EXECUTABLE} -B "${SNI_SRC_DIR}/android_sdk_gui.py" --self-test)
add_test(NAME sdk_installer_cli_help
         COMMAND ${Python3_EXECUTABLE} -B ${CMAKE_CURRENT_SOURCE_DIR}/tests/cli_check.py "${SNI_SRC_DIR}")
