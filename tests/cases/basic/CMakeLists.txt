cmake_minimum_required(VERSION 3.14)
project(basic VERSION 1.2.3 DESCRIPTION "A \"basic\" test project" LANGUAGES NONE)

# Set by run.cmake: AUTODOXYGEN_DIR, CPM_FILE, and optionally ADD_WITH
# (CPM or FetchContent), DOCS_ARGS (comma-separated arguments for
# autodoxygen_add_docs) and OLD_USAGE.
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
