"""Report colours (Excel, PDF) taken from the theme of the signed-in user."""

from reportlab.lib import colors

from core.services.themes import export_colors


def hex6(name):
    """`RRGGBB` of an `--export-*` token of the user's theme."""
    return export_colors()[name]


def argb(name):
    """`FFRRGGBB`, the form openpyxl wants."""
    return "FF" + hex6(name)


def pdf_color(name):
    return colors.HexColor("#" + hex6(name))
