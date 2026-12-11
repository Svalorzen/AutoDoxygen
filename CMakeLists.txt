cmake_minimum_required(VERSION 3.14)

project(AutoDoxygen VERSION 0.1.0 LANGUAGES NONE)

if(DEFINED AUTODOXY_HEADER_DIR)
    message(WARNING
        "AutoDoxygen: AUTODOXY_HEADER_DIR is no longer used, and no docs target "
        "was created from it. Call autodoxygen_add_docs(INPUT ${AUTODOXY_HEADER_DIR}) "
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

# Settings of the autodoc_<project>_serve targets.
set(AUTODOXY_SERVE_PORT 8000 CACHE STRING
    "Port the autodoc_<project>_serve targets serve the docs on; 0 picks any free port")
option(AUTODOXY_SERVE_OPEN
       "Open the docs in a web browser when an autodoc_<project>_serve target serves them" ON)

# autodoxygen_add_docs() runs in its caller's scope, so remember where our files are.
set_property(GLOBAL PROPERTY AUTODOXY_DOCS_DIR "${CMAKE_CURRENT_SOURCE_DIR}/docs")
set_property(GLOBAL PROPERTY AUTODOXY_AWESOME_DIR "${doxygen-awesome-css_SOURCE_DIR}")

# _autodoxygen_absolute(<var> <paths>...): sets <var> to the paths made
# absolute, relative to the calling CMakeLists.txt.
function(_autodoxygen_absolute var)
    set(result "")
    foreach(path IN LISTS ARGN)
        get_filename_component(path "${path}" ABSOLUTE BASE_DIR "${CMAKE_CURRENT_SOURCE_DIR}")
        list(APPEND result "${path}")
    endforeach()
    set(${var} "${result}" PARENT_SCOPE)
endfunction()

# _autodoxygen_doxyfile_list(<var> <values>...): sets <var> to the values as a
# Doxyfile list, each one quoted so it may contain spaces.
function(_autodoxygen_doxyfile_list var)
    set(result "")
    foreach(value IN LISTS ARGN)
        string(APPEND result " \"${value}\"")
    endforeach()
    string(STRIP "${result}" result)
    set(${var} "${result}" PARENT_SCOPE)
endfunction()

# autodoxygen_add_docs([INPUT <paths>...] [EXCLUDE <paths>...]
#                      [FILE_PATTERNS <patterns>...] [DOXYFILE <file>]
#                      [DEPENDS <files-or-targets>...] [ALL])
#
# Adds the target autodoc_<project>, which builds the docs of the calling
# project, and autodoc_<project>_serve, which builds them and serves them
# locally over HTTP (when Python is installed). Paths are relative to the
# calling CMakeLists.txt.
#
# INPUT          Folders and files to document; defaults to "include".
# EXCLUDE        Folders and files to leave out.
# FILE_PATTERNS  Which files to document in the INPUT folders; defaults to
#                *.h *.hh *.hpp *.hxx *.h++ *.md.
# DOXYFILE       Doxygen settings that override ours; it is read last.
# DEPENDS        More files that should rebuild the docs when they change,
#                such as ones the DOXYFILE adds, and targets to build before
#                the docs, such as header generators.
# ALL            Also build the docs as part of the default build.
function(autodoxygen_add_docs)
    cmake_parse_arguments(PARSE_ARGV 0 ARG "ALL" "DOXYFILE" "INPUT;EXCLUDE;FILE_PATTERNS;DEPENDS")
    if(ARG_UNPARSED_ARGUMENTS)
        message(FATAL_ERROR "autodoxygen_add_docs: unknown arguments: ${ARG_UNPARSED_ARGUMENTS}")
    endif()
    if(NOT ARG_INPUT)
        set(ARG_INPUT include)
    endif()
    if(NOT ARG_FILE_PATTERNS)
        set(ARG_FILE_PATTERNS *.h *.hh *.hpp *.hxx *.h++ *.md)
    endif()

    find_package(Doxygen REQUIRED OPTIONAL_COMPONENTS dot)

    # Values substituted into Doxyfile.in.
    get_property(AUTODOXY_DOCS_DIR GLOBAL PROPERTY AUTODOXY_DOCS_DIR)
    get_property(AUTODOXY_AWESOME_DIR GLOBAL PROPERTY AUTODOXY_AWESOME_DIR)
    set(AUTODOXY_PROJECT_NAME "${PROJECT_NAME}")
    set(AUTODOXY_PROJECT_VERSION "${PROJECT_VERSION}")
    string(REPLACE "\"" "\\\"" AUTODOXY_PROJECT_BRIEF "${PROJECT_DESCRIPTION}")
    set(AUTODOXY_OUTPUT_DIR "${CMAKE_CURRENT_BINARY_DIR}/docs/doxygen")

    # AutoDoxygen's own files are always excluded, so the docs never depend
    # on themselves.
    _autodoxygen_absolute(input ${ARG_INPUT})
    _autodoxygen_absolute(exclude ${ARG_EXCLUDE})
    list(APPEND exclude "${CMAKE_CURRENT_BINARY_DIR}/docs")
    _autodoxygen_doxyfile_list(AUTODOXY_INPUT ${input})
    _autodoxygen_doxyfile_list(AUTODOXY_EXCLUDE ${exclude})
    _autodoxygen_doxyfile_list(AUTODOXY_FILE_PATTERNS ${ARG_FILE_PATTERNS})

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

    # A DEPENDS entry that isn't an existing file is taken as a target, which
    # may also be defined after this call.
    set(extra_depends "")
    set(depend_targets "")
    foreach(dep IN LISTS ARG_DEPENDS)
        get_filename_component(path "${dep}" ABSOLUTE BASE_DIR "${CMAKE_CURRENT_SOURCE_DIR}")
        if(TARGET "${dep}" OR NOT EXISTS "${path}")
            list(APPEND depend_targets "${dep}")
        else()
            list(APPEND extra_depends "${path}")
        endif()
    endforeach()

    set(doxyfile "${CMAKE_CURRENT_BINARY_DIR}/docs/Doxyfile")
    set(index_file "${AUTODOXY_OUTPUT_DIR}/html/index.html")

    configure_file("${AUTODOXY_DOCS_DIR}/Doxyfile.in" "${doxyfile}" @ONLY)
    file(MAKE_DIRECTORY "${AUTODOXY_OUTPUT_DIR}")

    # The docs depend on what Doxygen reads: the files in INPUT, and the files
    # matching FILE_PATTERNS in its folders, minus EXCLUDE. CONFIGURE_DEPENDS
    # re-runs the globs on every build, so new files are noticed. Paths that
    # don't exist yet are taken as folders, such as for generated headers.
    set(found "")
    foreach(path IN LISTS input)
        if(EXISTS "${path}" AND NOT IS_DIRECTORY "${path}")
            list(APPEND found "${path}")
        else()
            set(globs "")
            foreach(pattern IN LISTS ARG_FILE_PATTERNS)
                list(APPEND globs "${path}/${pattern}")
            endforeach()
            file(GLOB_RECURSE files CONFIGURE_DEPENDS ${globs})
            list(APPEND found ${files})
        endif()
    endforeach()
    set(inputs "")
    foreach(file IN LISTS found)
        set(excluded FALSE)
        foreach(path IN LISTS exclude)
            string(FIND "${file}/" "${path}/" pos)
            if(pos EQUAL 0)
                set(excluded TRUE)
                break()
            endif()
        endforeach()
        if(NOT excluded)
            list(APPEND inputs "${file}")
        endif()
    endforeach()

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
    if(depend_targets)
        add_dependencies("autodoc_${PROJECT_NAME}" ${depend_targets})
    endif()

    # Browsers keep the settings of pages opened from disk, such as Doxygen
    # Awesome's dark mode, per page; served over HTTP, they apply to all of
    # them. USES_TERMINAL shows the server's output as it runs, and lets
    # Ctrl+C stop it.
    find_package(Python3 3.7 QUIET COMPONENTS Interpreter)
    if(Python3_Interpreter_FOUND)
        set(open "")
        if(AUTODOXY_SERVE_OPEN)
            set(open --open)
        endif()
        add_custom_target("autodoc_${PROJECT_NAME}_serve"
                          COMMAND "${Python3_EXECUTABLE}" "${AUTODOXY_DOCS_DIR}/serve.py"
                                  "${AUTODOXY_OUTPUT_DIR}/html" --port "${AUTODOXY_SERVE_PORT}" ${open}
                          USES_TERMINAL VERBATIM)
        add_dependencies("autodoc_${PROJECT_NAME}_serve" "autodoc_${PROJECT_NAME}")
    else()
        message(STATUS "AutoDoxygen: Python 3.7 or newer wasn't found, so there is "
                       "no autodoc_${PROJECT_NAME}_serve target to serve the docs.")
    endif()
endfunction()

# Tests, only when AutoDoxygen is the top-level project; run them with ctest.
if(CMAKE_SOURCE_DIR STREQUAL CMAKE_CURRENT_SOURCE_DIR)
    enable_testing()
    add_subdirectory(tests)
endif()
