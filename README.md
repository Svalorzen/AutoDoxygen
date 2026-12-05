Auto-Doxygen
============

This is a project that allows you to painlessly setup Doxygen for your C++
repository, while using [Doxygen Awesome](https://github.com/jothepro/doxygen-awesome-css)
to create a visually appealing documentation.

It needs [Doxygen](https://www.doxygen.nl). If [Graphviz](https://graphviz.org)
is installed too, the docs include class and include graphs.

Simply add to your main `CMakeLists.txt` file the following, using
[CPM](https://github.com/cpm-cmake/CPM.cmake) (CMake's `FetchContent` works
too):
```cmake
CPMAddPackage(
    GITHUB_REPOSITORY "svalorzen/AutoDoxygen"
    GIT_TAG "v0.1.0"
)
autodoxygen_add_docs(HEADER_DIR "include")
```
This adds the target `autodoc_<project>`, named after your `project()`, which
generates the docs in `<build dir>/docs/doxygen/html`:
```sh
cmake --build build --target autodoc_<project>
```
The docs are not part of the default build; pass `ALL` to
`autodoxygen_add_docs()` if you want them to be.

`HEADER_DIR` is the folder that contains the header files to document, relative
to the `CMakeLists.txt` calling the function; it defaults to `include`.

Every project that calls `autodoxygen_add_docs()` gets its own target, so the
docs of nested projects can be built separately.

Calling `autodoxygen_add_docs()` requires Doxygen when configuring. If your
project may be built without it, for example when it is used as a dependency,
you can make the docs optional:
```cmake
option(MYLIB_BUILD_DOCS "Build the documentation" ${PROJECT_IS_TOP_LEVEL})
if(MYLIB_BUILD_DOCS)
    CPMAddPackage(
        GITHUB_REPOSITORY "svalorzen/AutoDoxygen"
        GIT_TAG "v0.1.0"
    )
    autodoxygen_add_docs(HEADER_DIR "include")
endif()
```
With `PROJECT_IS_TOP_LEVEL` (CMake 3.21+) as the default, the docs are on when
your project is built on its own and off when it is used as a dependency.

Changing settings
-----------------

To change any Doxygen setting, write the settings you want in a file and pass
it as `DOXYFILE`:
```cmake
autodoxygen_add_docs(HEADER_DIR "include" DOXYFILE "docs/Doxyfile")
```
The file is read after AutoDoxygen's own settings, so its values win; use `+=`
to add to a list instead of replacing it. Relative paths in it are relative to
the `CMakeLists.txt` calling the function. For example, to use your README as
the main page and add a stylesheet:
```
USE_MDFILE_AS_MAINPAGE = README.md
INPUT                 += README.md
HTML_EXTRA_STYLESHEET += docs/extra.css
```
The docs are rebuilt when the headers, the Markdown files next to them or the
`DOXYFILE` change. To also rebuild them when files added by the `DOXYFILE`
change, list those files in `DEPENDS`:
```cmake
autodoxygen_add_docs(HEADER_DIR "include" DOXYFILE "docs/Doxyfile"
                     DEPENDS "README.md" "docs/extra.css")
```

Tests
-----

The tests in `tests/` build small projects that use AutoDoxygen and check the
results. They need Doxygen and network access, and run when this repository is
built on its own:
```sh
cmake -S . -B build
cd build && ctest --output-on-failure
```
