# Each test copies a small project from cases/, configures and builds it
# against this AutoDoxygen, and checks the result; see run.cmake.
# Run them from the build folder with: ctest --output-on-failure

find_package(Doxygen REQUIRED OPTIONAL_COMPONENTS dot)

# The test projects add AutoDoxygen with CPM.
set(cpm_version 0.43.2)
set(cpm_file "${CMAKE_CURRENT_BINARY_DIR}/CPM_${cpm_version}.cmake")
if(NOT EXISTS "${cpm_file}")
    file(DOWNLOAD "https://github.com/cpm-cmake/CPM.cmake/releases/download/v${cpm_version}/CPM.cmake"
         "${cpm_file}"
         EXPECTED_HASH SHA256=49a3bef91ceb65bb66d57255e12d1ffd22abc2f6408fa9fe4534c544a2f232aa)
endif()

set(have_dot NO)
if(TARGET Doxygen::dot)
    set(have_dot YES)
endif()

find_package(Python3 3.7 COMPONENTS Interpreter)

set(cpm_tests basic rebuild inputs generated default-build override nested no-dot no-python old-usage)
# The serve test needs Python, and stops the server with a POSIX signal.
if(Python3_Interpreter_FOUND AND NOT WIN32)
    list(APPEND cpm_tests serve)
endif()
foreach(case add-cpm add-fetchcontent ${cpm_tests})
    add_test(NAME ${case}
             COMMAND "${CMAKE_COMMAND}"
                     "-DCASE=${case}"
                     "-DCASES_DIR=${CMAKE_CURRENT_SOURCE_DIR}/cases"
                     "-DWORK_DIR=${CMAKE_CURRENT_BINARY_DIR}/${case}"
                     "-DAUTODOXYGEN_DIR=${PROJECT_SOURCE_DIR}"
                     "-DCPM_FILE=${cpm_file}"
                     "-DCPM_CACHE=${CMAKE_CURRENT_BINARY_DIR}/cpm-cache"
                     "-DGENERATOR=${CMAKE_GENERATOR}"
                     "-DMAKE_PROGRAM=${CMAKE_MAKE_PROGRAM}"
                     "-DDOXYGEN_EXECUTABLE=${DOXYGEN_EXECUTABLE}"
                     "-DDOXYGEN_VERSION=${DOXYGEN_VERSION}"
                     "-DHAVE_DOT=${have_dot}"
                     "-DPYTHON_EXECUTABLE=${Python3_EXECUTABLE}"
                     -P "${CMAKE_CURRENT_SOURCE_DIR}/run.cmake")
endforeach()

# add-cpm downloads Doxygen Awesome into the tests' CPM cache, which the
# other tests that use CPM then reuse instead of downloading it again.
set_tests_properties(add-cpm PROPERTIES FIXTURES_SETUP cpm-cache)
set_tests_properties(${cpm_tests} PROPERTIES FIXTURES_REQUIRED cpm-cache)
