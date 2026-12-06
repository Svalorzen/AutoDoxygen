cmake_minimum_required(VERSION 3.14)
project(basic VERSION 1.2.3 DESCRIPTION "A \"basic\" test project" LANGUAGES NONE)

# Set by run.cmake: AUTODOXYGEN_DIR, CPM_FILE, and optionally ADD_WITH
# (CPM or FetchContent), DOCS_ARGS (comma-separated arguments for
# autodoxygen_add_docs), OLD_USAGE and GENERATED.
if(OLD_USAGE)
    set(AUTODOXY_HEADER_DIR "include")
endif()

if(ADD_WITH STREQUAL "FetchContent")
    include(FetchContent)
    FetchContent_Declare(AutoDoxygen SOURCE_DIR "${AUTODOXYGEN_DIR}")
    FetchContent_MakeAvailable(AutoDoxygen)
else()
    include("${CPM_FILE}")
    CPMAddPackage(NAME AutoDoxygen SOURCE_DIR "${AUTODOXYGEN_DIR}")
endif()

if(NOT OLD_USAGE)
    string(REPLACE "," ";" docs_args "${DOCS_ARGS}")
    autodoxygen_add_docs(${docs_args})
endif()

# A header generated during the build into the build folder; the target is
# defined after autodoxygen_add_docs() on purpose.
if(GENERATED)
    set(generated "${CMAKE_CURRENT_BINARY_DIR}/generated/gen/generated.hpp")
    add_custom_command(OUTPUT "${generated}"
                       COMMAND "${CMAKE_COMMAND}" -E make_directory "${CMAKE_CURRENT_BINARY_DIR}/generated/gen"
                       COMMAND "${CMAKE_COMMAND}" -E copy "${CMAKE_CURRENT_SOURCE_DIR}/generated.hpp.in" "${generated}"
                       DEPENDS generated.hpp.in)
    add_custom_target(codegen DEPENDS "${generated}")
endif()
