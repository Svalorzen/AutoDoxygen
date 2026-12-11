Auto-Doxygen
============

This is a project that allows you to quickly set up Doxygen for your C++
repository, while using [Doxygen Awesome](https://github.com/jothepro/doxygen-awesome-css)
to create visually appealing documentation.

It needs [Doxygen](https://www.doxygen.nl). If [Graphviz](https://graphviz.org)
is installed too, the docs include diagrams for class hierarchies and `#include`
dependencies.

Simply add to your main `CMakeLists.txt` file the following, using
[CPM](https://github.com/cpm-cmake/CPM.cmake) (CMake's `FetchContent` works
too):
```cmake
CPMAddPackage(
    GITHUB_REPOSITORY "svalorzen/AutoDoxygen"
    GIT_TAG "v0.1.0"
)
autodoxygen_add_docs() # Doxygen is required here
```
This adds the target `autodoc_<project>`, named after your `project()`, which
can be used to manually generate the docs in `<build dir>/docs/doxygen/html`:
```sh
cmake --build build --target autodoc_<project>
```
`autodoxygen_add_docs` supports the following options; paths are relative to
the `CMakeLists.txt` calling it:
- `INPUT <paths>...`: Folders and files to document; defaults to `include`.
- `EXCLUDE <paths>...`: Folders and files to leave out.
- `FILE_PATTERNS <patterns>...`: Which files to document in the `INPUT`
  folders; replaces the default `*.h *.hh *.hpp *.hxx *.h++ *.md`.
- `DOXYFILE <file>`: Doxygen settings that override ours (see below); it is
  read last.
- `DEPENDS <files-or-targets>...`: More files that should rebuild the docs when
  they change, such as ones the `DOXYFILE` adds, and targets to build before
  the docs, such as header generators.
- `ALL`: Also build the docs as part of the default build.

The `autodoc` target only rebuilds documentation when the files selected via the
`autodoxygen_add_docs` options change. Changes in files selected only via a
custom Doxyfile will not be automatically tracked (use `DEPENDS`).

**Important**: if an `INPUT` folder contains your build folder, add the build
folder to `EXCLUDE`.

Every project that calls `autodoxygen_add_docs()` gets its own target, so the
docs of nested projects can be built separately.

Viewing the docs
----------------

To see the docs, build the target `autodoc_<project>_serve`:
```sh
cmake --build build --target autodoc_<project>_serve
```
It builds the docs if needed, serves them at `http://127.0.0.1:8000/`, and opens
them in your web browser; press Ctrl+C to stop it. While it runs, you can
rebuild the docs from another terminal and reload the page. It needs Python 3.7
or newer; without it, the target isn't created.

Two cache variables change what it does:
- `AUTODOXY_SERVE_PORT`: the port to serve on, 8000 by default; `0` picks any
  free port.
- `AUTODOXY_SERVE_OPEN`: set it to `OFF` to only print the address, without
  opening a browser.

Opening the HTML files directly works too, but browsers then keep the settings
of each page, such as the dark mode, separately.

Changing Doxygen settings
-------------------------

To change any Doxygen setting, write the settings you want in a file and pass
it as `DOXYFILE`:
```cmake
autodoxygen_add_docs(INPUT "include" "README.md" DOXYFILE "docs/Doxyfile")
```
Options listed in the file will override AutoDoxygen's defaults; use `+=` to add
to a list instead of replacing it. Relative paths in it are relative to the
`CMakeLists.txt` calling the function. For example, to use the README passed in
`INPUT` above as the main page and add a stylesheet:
```
USE_MDFILE_AS_MAINPAGE = README.md
HTML_EXTRA_STYLESHEET += docs/extra.css
```
The docs are also rebuilt when the `DOXYFILE` changes. To rebuild them when
other files it uses change, list those files in `DEPENDS`:
```cmake
autodoxygen_add_docs(INPUT "include" "README.md" DOXYFILE "docs/Doxyfile"
                     DEPENDS "docs/extra.css")
```

Tests
-----

The tests in `tests/` build small projects that use AutoDoxygen and check the
results. They need Doxygen and network access (to download CPM and Doxygen
Awesome), and run when this repository is built on its own:
```sh
cmake -S . -B build
cd build && ctest --output-on-failure
```
