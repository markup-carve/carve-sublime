# Carve for Sublime Text

Carve syntax support for Sublime Text 4 build 4050 or later. The package uses the maintained Carve TextMate grammar. See the [Carve documentation](https://markup-carve.github.io/carve/) for the markup language.

## Features

- Highlighting for `.crv` files and embedded fence languages. The syntax reads Carve 0.2 source.
- Formatting, import, and navigation commands.

## Install

In Package Control, run **Install Package** and select **Carve**.

## Usage

Open a `.crv` file; Sublime selects the Carve syntax automatically.

The render builds and the import command need the Carve 0.2 command line (`npm install -g @markup-carve/carve`). They do not work with a 0.1 `carve`.

## Documentation

- [Carve documentation](https://markup-carve.github.io/carve/)
- [Setup and full guide](docs/guide.md)
- [Documentation index](docs/README.md)

## License

[MIT](LICENSE)
