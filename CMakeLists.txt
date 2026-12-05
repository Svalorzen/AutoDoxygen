cmake_minimum_required(VERSION 3.23)

project(AutoDoxygen VERSION 0.0.1)

include(cmake/CPM.cmake)
CPMAddPackage(
    GITHUB_REPOSITORY "jothepro/doxygen-awesome-css"
    GIT_TAG v2.3.3
)

find_package(Doxygen REQUIRED)

if (NOT DEFINED AUTODOXY_HEADER_DIR)
    set(AUTODOXY_HEADER_DIR "include")
endif()

set(DOXYGEN_INPUT_DIR "${CMAKE_SOURCE_DIR}/${AUTODOXY_HEADER_DIR}")
set(DOXYGEN_OUTPUT_DIR "${CMAKE_BINARY_DIR}/docs/doxygen")
set(DOXYGEN_INDEX_FILE "${DOXYGEN_OUTPUT_DIR}/html/index.html")

file(MAKE_DIRECTORY ${DOXYGEN_OUTPUT_DIR})

set(DOXYFILE_IN_DIR "${CMAKE_CURRENT_SOURCE_DIR}/docs")
set(DOXYFILE_IN "${DOXYFILE_IN_DIR}/Doxyfile.in")
set(DOXYFILE_OUT "${CMAKE_CURRENT_BINARY_DIR}/Doxyfile")

configure_file("${DOXYFILE_IN}" "${DOXYFILE_OUT}" @ONLY)

# CONFIGURE_DEPENDS re-runs the glob on every build, so new files are noticed.
file(GLOB_RECURSE DOC_INPUTS CONFIGURE_DEPENDS
     "${DOXYGEN_INPUT_DIR}/*.h"
     "${DOXYGEN_INPUT_DIR}/*.hh"
     "${DOXYGEN_INPUT_DIR}/*.hpp"
     "${DOXYGEN_INPUT_DIR}/*.hxx"
     "${DOXYGEN_INPUT_DIR}/*.h++"
     "${DOXYGEN_INPUT_DIR}/*.md")

add_custom_command(OUTPUT ${DOXYGEN_INDEX_FILE}
                   DEPENDS "${DOXYFILE_OUT}" ${DOC_INPUTS} "${DOXYFILE_IN_DIR}/custom.css" "${DOXYFILE_IN_DIR}/header.html"
                   COMMAND ${DOXYGEN_EXECUTABLE} ${DOXYFILE_OUT}
                   COMMENT "Generating docs")

add_custom_target(Doxygen ALL DEPENDS ${DOXYGEN_INDEX_FILE})
