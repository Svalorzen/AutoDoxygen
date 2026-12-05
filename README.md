Auto-Doxygen
============

This is a project that allows you to painlessly setup Doxygen for your C++
repository, while using [Doxygen Awesome](https://github.com/jothepro/doxygen-awesome-css)
to create a visually appealing documentation.

The specific settings used are not really meant to be configured; if you want to
change them feel free to fork this repo for your own usage.

Simply add to your main `CMakeLists.txt` file the following:
```cmake
CPMAddPackage(
    GITHUB_REPOSITORY "svalorzen/AutoDoxygen"
    GIT_TAG "main"
)
autodoxygen_add_docs(HEADER_DIR "include")
```
This adds the target `autodoc_<project>`, named after your `project()`, which
generates the docs in `<build dir>/docs/doxygen/html`.

`HEADER_DIR` is the folder that contains the header files to document, relative
to the `CMakeLists.txt` calling the function; it defaults to `include`.

Every project that calls `autodoxygen_add_docs()` gets its own target, so the
docs of nested projects can be built separately.
