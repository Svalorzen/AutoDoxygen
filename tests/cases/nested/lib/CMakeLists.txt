cmake_minimum_required(VERSION 3.14)
project(lib LANGUAGES NONE)

include("${CPM_FILE}")
CPMAddPackage(NAME AutoDoxygen SOURCE_DIR "${AUTODOXYGEN_DIR}")
autodoxygen_add_docs()
