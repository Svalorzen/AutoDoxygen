cmake_minimum_required(VERSION 3.14)

project(AutoDoxygen VERSION 0.1.0 LANGUAGES NONE)

if(DEFINED AUTODOXY_HEADER_DIR)
    message(WARNING
        "AutoDoxygen: AUTODOXY_HEADER_DIR is no longer used, and no docs target "
        "was created from it. Call autodoxygen_add_docs(HEADER_DIR ${AUTODOXY_HEADER_DIR}) "
        "after adding the package instead; see the README.")
endif()

# Fetch Doxygen Awesome through CPM when the project uses it, so its source
# cache applies, and through CMake's FetchContent otherwise.
set(awesome_version v2.5.0)
if(COMMAND CPMAddPackage)
    CPMAddPackage(
        NAME doxygen-awesome-css
        GITHUB_REPOSITORY "jothepro/doxygen-awesome-css"
        GIT_TAG ${awesome_version}
        DOWNLOAD_ONLY YES
    )
else()
    include(FetchContent)
    FetchContent_Declare(doxygen-awesome-css
        GIT_REPOSITORY "https://github.com/jothepro/doxygen-awesome-css.git"
        GIT_TAG ${awesome_version}
        GIT_SHALLOW TRUE
    )
    FetchContent_MakeAvailable(doxygen-awesome-css)
endif()

# autodoxygen_add_docs() runs in its caller's scope, so remember where our files are.
set_property(GLOBAL PROPERTY AUTODOXY_DOCS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/docs")
set_property(GLOBAL PROPERTY AUTODOXY_AWESOME_DIR "${doxygen-awesome-css_SOURCE_DIR}")

# autodoxygen_add_docs([HEADER_DIR <dir>] [DOXYFILE <file>]
#                      [DEPENDS <files>...] [ALL])
#
# Adds the target autodoc_<project>, which builds the docs of the calling
# project. Paths are relative to the calling CMakeLists.txt.
#
# HEADER_DIR  Folder with the headers to document; defaults to "include".
# DOXYFILE    Doxygen settings that override ours; it is read last.
# DEPENDS     More files that should rebuild the docs when they change,
#             such as ones the DOXYFILE adds.
# ALL         Also build the docs as part of the default build.
function(autodoxygen_add_docs)
    cmake_parse_arguments(PARSE_ARGV 0 ARG "ALL" "HEADER_DIR;DOXYFILE" "DEPENDS")
    if(ARG_UNPARSED_ARGUMENTS)
        message(FATAL_ERROR "autodoxygen_add_docs: unknown arguments: ${ARG_UNPARSED_ARGUMENTS}")
    endif()
    if(NOT DEFINED ARG_HEADER_DIR)
        set(ARG_HEADER_DIR "include")
    endif()

    find_package(Doxygen REQUIRED OPTIONAL_COMPONENTS dot)

    # Values substituted into Doxyfile.in.
    get_property(AUTODOXY_DOCS_DIR GLOBAL PROPERTY AUTODOXY_DOCS_DIR)
    get_property(AUTODOXY_AWESOME_DIR GLOBAL PROPERTY AUTODOXY_AWESOME_DIR)
    set(AUTODOXY_PROJECT_NAME "${PROJECT_NAME}")
    set(AUTODOXY_PROJECT_VERSION "${PROJECT_VERSION}")
    string(REPLACE "\"" "\\\"" AUTODOXY_PROJECT_BRIEF "${PROJECT_DESCRIPTION}")
    get_filename_component(AUTODOXY_INPUT_DIR "${ARG_HEADER_DIR}" ABSOLUTE
                           BASE_DIR "${CMAKE_CURRENT_SOURCE_DIR}")
    set(AUTODOXY_OUTPUT_DIR "${CMAKE_CURRENT_BINARY_DIR}/docs/doxygen")

    # Graphs need Graphviz's dot, so only draw them when it's installed.
    set(AUTODOXY_HAVE_DOT NO)
    set(AUTODOXY_DOT_PATH "")
    if(TARGET Doxygen::dot)
        set(AUTODOXY_HAVE_DOT YES)
        get_target_property(dot Doxygen::dot IMPORTED_LOCATION)
        get_filename_component(AUTODOXY_DOT_PATH "${dot}" DIRECTORY)
    endif()

    # Doxygen Awesome's extensions need their scripts in the page header, and
    # the header template differs between Doxygen versions: start from the
    # installed Doxygen's own default header and add the scripts to it.
    set(header_dir "${CMAKE_CURRENT_BINARY_DIR}/docs/default-header")
    set(extensions_file "${AUTODOXY_DOCS_DIR}/header-extensions.html")
    file(MAKE_DIRECTORY "${header_dir}")
    execute_process(COMMAND "${DOXYGEN_EXECUTABLE}" -w html header.html footer.html style.css
                    WORKING_DIRECTORY "${header_dir}"
                    RESULT_VARIABLE result OUTPUT_QUIET ERROR_QUIET)
    if(NOT result EQUAL 0)
        message(FATAL_ERROR "autodoxygen_add_docs: could not get Doxygen's default header.")
    endif()
    file(READ "${header_dir}/header.html" header)
    file(READ "${extensions_file}" extensions)
    string(REPLACE "</head>" "${extensions}</head>" header "${header}")
    file(WRITE "${header_dir}/header-awesome.html" "${header}")
    # configure_file only rewrites the header when it changed, so the docs
    # aren't rebuilt after every CMake run.
    set(AUTODOXY_HEADER "${CMAKE_CURRENT_BINARY_DIR}/docs/header.html")
    configure_file("${header_dir}/header-awesome.html" "${AUTODOXY_HEADER}" COPYONLY)
    set_property(DIRECTORY APPEND PROPERTY CMAKE_CONFIGURE_DEPENDS "${extensions_file}")

    # Doxygen >= 1.10 has its own copy button, which would duplicate Doxygen
    # Awesome's; older versions don't know the setting.
    set(AUTODOXY_COPY_CLIPBOARD "")
    if(DOXYGEN_VERSION VERSION_GREATER_EQUAL 1.10)
        set(AUTODOXY_COPY_CLIPBOARD "HTML_COPY_CLIPBOARD    = NO")
    endif()

    set(AUTODOXY_USER_INCLUDE "")
    set(user_doxyfile "")
    if(ARG_DOXYFILE)
        get_filename_component(user_doxyfile "${ARG_DOXYFILE}" ABSOLUTE
                               BASE_DIR "${CMAKE_CURRENT_SOURCE_DIR}")
        set(AUTODOXY_USER_INCLUDE "@INCLUDE = \"${user_doxyfile}\"")
    endif()

    set(extra_depends "")
    foreach(file IN LISTS ARG_DEPENDS)
        get_filename_component(file "${file}" ABSOLUTE BASE_DIR "${CMAKE_CURRENT_SOURCE_DIR}")
        list(APPEND extra_depends "${file}")
    endforeach()

    set(doxyfile "${CMAKE_CURRENT_BINARY_DIR}/docs/Doxyfile")
    set(index_file "${AUTODOXY_OUTPUT_DIR}/html/index.html")

    configure_file("${AUTODOXY_DOCS_DIR}/Doxyfile.in" "${doxyfile}" @ONLY)
    file(MAKE_DIRECTORY "${AUTODOXY_OUTPUT_DIR}")

    # CONFIGURE_DEPENDS re-runs the glob on every build, so new files are noticed.
    file(GLOB_RECURSE inputs CONFIGURE_DEPENDS
         "${AUTODOXY_INPUT_DIR}/*.h"
         "${AUTODOXY_INPUT_DIR}/*.hh"
         "${AUTODOXY_INPUT_DIR}/*.hpp"
         "${AUTODOXY_INPUT_DIR}/*.hxx"
         "${AUTODOXY_INPUT_DIR}/*.h++"
         "${AUTODOXY_INPUT_DIR}/*.md")

    # Running from the caller's folder makes relative paths in DOXYFILE
    # resolve from there.
    add_custom_command(OUTPUT "${index_file}"
                       DEPENDS "${doxyfile}" ${user_doxyfile} ${extra_depends} ${inputs}
                               "${AUTODOXY_DOCS_DIR}/custom.css" "${AUTODOXY_HEADER}"
                       COMMAND "${DOXYGEN_EXECUTABLE}" "${doxyfile}"
                       WORKING_DIRECTORY "${CMAKE_CURRENT_SOURCE_DIR}"
                       COMMENT "Generating docs for ${PROJECT_NAME}")

    set(all "")
    if(ARG_ALL)
        set(all ALL)
    endif()
    add_custom_target("autodoc_${PROJECT_NAME}" ${all} DEPENDS "${index_file}")
endfunction()

# Tests, only when AutoDoxygen is the top-level project; run them with ctest.
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    enable_testing()
    add_subdirectory(tests)
endif()
