cmake_minimum_required(VERSION 3.14)
project(top LANGUAGES NONE)

# Both this project and lib/ add AutoDoxygen; CPM only adds it once.
include("${CPM_FILE}")
CPMAddPackage(NAME AutoDoxygen SOURCE_DIR "${AUTODOXYGEN_DIR}")
autodoxygen_add_docs()

add_subdirectory(lib)
