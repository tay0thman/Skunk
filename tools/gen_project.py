"""Generate the Skunk plug-in's command classes, toolbar, Yak manifest and icons from tools/commands.json.

    python gen_project.py

Writes, in ../src:
    Skunk/Commands.g.cs                 one Rhino command class per command -> Skunk.SkunkEntry.<Command>(doc, mode)
    Skunk/package/manifest.yml          the Yak manifest (identity from commands.json "plugin"; the version is filled in
                                        by Yak from Skunk.rhp, whose version is ../src/Version.props)
    Skunk/package/icon.png, Skunk/Resources/Skunk.ico    the package and plug-in icons
    Skunk.Core/Resources/Skunk.rui      the toolbar: ONE "Skunk" toolbar; a toolbar separator between its sections
                                        (Architecture, Annotate, Manage, View) and between the groups of similar
                                        buttons in a section (commands.json "group"). Compiled into the plug-in.
    Skunk.Core/Core/CommandList.g.cs    the engine's own list of commands (keyboard alias dialog, tests)
    Skunk.Core/Resources/*.ico, *.png   the Skunk Attributes panel's tab icons and the About logo

Safe to re-run. The plug-in id and the command ids are written out in commands.json and must never change: toolbars,
macros and Rhino's registry know Skunk by them. The other ids are uuid5 values derived from the plug-in id, so they
are the same on every machine. The version is src/Version.props (edited by hand; nothing here writes it).
"""
import json
import os
import sys
import uuid
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import icons  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, ".."))
PLUGIN = os.path.join(ROOT, "src", "Skunk")
CORE = os.path.join(ROOT, "src", "Skunk.Core")
RUI = os.path.join(CORE, "Resources", "Skunk.rui")
COMMANDS = os.path.join(HERE, "commands.json")

PLUGIN_ID = "f13025f7-108d-504b-80fb-7ff84ca963ea"
NS = uuid.UUID(PLUGIN_ID)


def new_id(name):
    return str(uuid.uuid5(NS, name))


def load_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def write_text(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(path, ROOT))


def write_bytes(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    print("wrote", os.path.relpath(path, ROOT))


def main():
    cfg = load_json(COMMANDS)
    commands = cfg["commands"]
    check(cfg)
    write_text(RUI, build_rui(cfg))
    write_command_classes(commands)
    write_manifest(cfg["plugin"])
    write_command_list(commands)
    package_icons()
    panel_icons(commands)
    about_logo()


def check(cfg):
    """Ids are what Rhino, toolbars and macros know Skunk by: present, valid, unique, and the plug-in's own unchanged."""
    if cfg["plugin"]["id"] != PLUGIN_ID:
        raise SystemExit("commands.json: the plug-in id must stay " + PLUGIN_ID)
    seen = {}
    for c in cfg["commands"]:
        if not c.get("id"):
            raise SystemExit("commands.json: %s has no id - a new command gets \"id\": \"%s\"" % (c["name"], new_id("command." + c["name"])))
        guid = str(uuid.UUID(c["id"]))
        if guid in seen:
            raise SystemExit("commands.json: %s and %s have the same id" % (seen[guid], c["name"]))
        seen[guid] = c["name"]


PANEL_ICON_SIZES = (16, 20, 24, 32, 40, 48, 64)


def package_icons():
    """The Yak package's icon (64 px) and the plug-in's own .ico, both from the Skunk logo."""
    import render_png
    png = render_png.render(icons.svg("skunk", "light", "Architecture"), 64)
    if png is None:
        print("package icons skipped (needs Microsoft Edge and Pillow); keeping the existing ones")
        return
    write_bytes(os.path.join(PLUGIN, "package", "icon.png"), png)
    import io
    from PIL import Image
    ico = io.BytesIO()
    Image.open(io.BytesIO(png)).convert("RGBA").save(ico, format="ICO", sizes=[(16, 16), (24, 24), (32, 32), (48, 48), (64, 64)])
    write_bytes(os.path.join(PLUGIN, "Resources", "Skunk.ico"), ico.getvalue())


def about_logo():
    """The Skunk logo for the About dialog (SkAbout), light and dark, compiled into the plug-in."""
    import render_png
    for theme in ("light", "dark"):
        png = render_png.render(icons.svg("skunk", theme, "Architecture"), 96)
        if png is None:
            print("About logo skipped (needs Microsoft Edge and Pillow); keeping the existing one")
            return
        write_bytes(os.path.join(CORE, "Resources", "Skunk.About.%s.png" % theme), png)


def panel_icons(commands):
    """The Skunk Attributes panel's tab icon (SkProperties' button icon), light and dark, as multi-size .ico
    files compiled into the plug-in; Rhino loads a panel icon from an assembly resource."""
    import render_png
    cmd = next(c for c in commands if c["name"] == "SkProperties")
    for theme in ("light", "dark"):
        pngs = []
        for size in PANEL_ICON_SIZES:
            png = render_png.render(icons.svg(cmd["icon"], theme, cmd["section"]), size)
            if png is None:
                print("panel icons skipped (needs Microsoft Edge and Pillow); keeping existing ones")
                return
            pngs.append(png)
        write_bytes(os.path.join(CORE, "Resources", "SkunkAttributes.%s.ico" % theme), render_png.ico_multi(pngs))


def write_command_list(commands):
    """The engine's own list of Skunk commands (name, toolbar label, section): the keyboard alias dialog uses it."""
    def cs(text):
        return text.replace("\\", "\\\\").replace('"', '\\"')
    lines = ["// <auto-generated> by tools/gen_project.py from tools/commands.json - do not edit. </auto-generated>",
             "namespace Skunk.Core", "{",
             "    /// <summary>Every Skunk command: name, toolbar label and toolbar section.</summary>",
             "    internal static class CommandList", "    {",
             "        internal static readonly (string Name, string Label, string Section)[] All =", "        {"]
    lines += ['            ("%s", "%s", "%s"),' % (cs(c["name"]), cs(c.get("label", c["name"])), cs(c.get("section", "")))
              for c in commands]
    lines += ["        };", "    }", "}", ""]
    write_text(os.path.join(CORE, "Core", "CommandList.g.cs"), "\n".join(lines))


def write_command_classes(commands):
    """One Rhino command class per command; the work is in Skunk.SkunkEntry (src/Skunk.Core)."""
    lines = ["// <auto-generated> by tools/gen_project.py from tools/commands.json - do not edit. </auto-generated>",
             "using Rhino;", "using Rhino.Commands;", "", "namespace Skunk.Plugin", "{"]
    for i, c in enumerate(commands):
        name = c["name"]
        lines += [""] if i else []
        lines += ["    /// <summary>%s</summary>" % escape(c["description"]),
                  '    [System.Runtime.InteropServices.Guid("%s")]' % c["id"],
                  "    public sealed class %sCommand : Command" % name, "    {",
                  '        public override string EnglishName => "%s";' % name, "",
                  "        protected override Result RunCommand(RhinoDoc doc, RunMode mode) => SkunkEntry.%s(doc, mode);" % name,
                  "    }"]
    lines += ["}", ""]
    write_text(os.path.join(PLUGIN, "Commands.g.cs"), "\n".join(lines))


def write_manifest(plugin):
    """The Yak manifest. $version: Yak fills in the version of Skunk.rhp, so the package always has the plug-in's."""
    def yaml_str(s):
        return "'" + str(s).replace("'", "''") + "'"
    lines = ["name: " + plugin["name"], "version: $version", "authors:", "- " + yaml_str(plugin["author"]),
             "description: >", "  " + plugin["description"].replace("\n", " "),
             "url: " + yaml_str(plugin["url"]), "icon: icon.png", "keywords:"]
    lines += ["- " + yaml_str(k) for k in plugin["keywords"]]
    lines += ["- guid:" + plugin["id"], ""]
    write_text(os.path.join(PLUGIN, "package", "manifest.yml"), "\n".join(lines))


def loc(tag, text, n):
    pad = " " * n
    return "%s<%s>\n%s  <locale_1033>%s</locale_1033>\n%s</%s>" % (pad, tag, pad, escape(text), pad, tag)


def indent(text, n):
    return "\n".join(" " * n + line for line in text.splitlines())


def build_rui(cfg):
    """One "Skunk" toolbar with every command. A toolbar separator (a spacer item, as in Rhino's default.rui)
    goes between its sections (Architecture, Annotate, Manage, View) and between the groups of similar buttons
    within a section (commands.json "group"; a command without one is in its section's group)."""
    title = cfg.get("title", "Skunk")
    group_id, toolbar_id, logo_icon = new_id("toolbar.group"), new_id("toolbar.main"), new_id("logo.icon")
    sections = cfg["sections"]
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<RhinoUI major_ver="5" minor_ver="0" guid="%s" localize="False" default_language_id="1033" '
           'sidebar_one="00000000-0000-0000-0000-000000000000" dpi_scale="100">' % group_id,
           "  <extend_rhino_menus />", "  <menus />", "  <tool_bar_groups>",
           '    <tool_bar_group guid="%s" dock_bar_guid64="%s" active_tool_bar_group="%s" single_file="False" '
           'hide_single_tab="True" point_floating="0,0">' % (group_id, new_id("toolbar.dockbar"), toolbar_id),
           loc("text", title, 6),
           '      <tool_bar_group_item guid="%s" major_version="1" minor_version="1">' % new_id("toolbar.groupitem.main"),
           loc("text", title, 8),
           "        <tool_bar_id>%s</tool_bar_id>" % toolbar_id,
           "      </tool_bar_group_item>",
           '      <dock_bar_info dpi_scale="0" dock_bar="False" docking="False" horz="True" visible="True" '
           'floating="True" mru_float_style="0" bar_id="0" mru_width="0" point_pos="0,0" float_point="0,0" '
           'dock_location="top" float_size="0,0" />',
           "    </tool_bar_group>", "  </tool_bar_groups>", "  <tool_bars>",
           '    <tool_bar guid="%s" bitmap_id="%s">' % (toolbar_id, logo_icon), loc("text", title, 6)]
    first = True
    for s in sections:
        members = [c for c in cfg["commands"] if c.get("toolbar", True) and c["section"] == s]
        if not members:
            continue
        if not first:
            out.append('      <tool_bar_item guid="%s" button_style="spacer" />' % new_id("toolbar.spacer." + s))
        first = False
        group = None
        for c in members:
            g = c.get("group", s)
            if group is not None and g != group:
                out.append('      <tool_bar_item guid="%s" button_style="spacer" />' % new_id("toolbar.spacer." + s + "." + g))
            group = g
            out += ['      <tool_bar_item guid="%s">' % new_id(c["name"] + ".item"), loc("text", c.get("label", c["name"]), 8),
                    "        <left_macro_id>%s</left_macro_id>" % c["id"]]
            if c.get("right"):
                out.append("        <right_macro_id>%s</right_macro_id>" % new_id(c["name"] + ".right"))
            out.append("      </tool_bar_item>")
    out += ["    </tool_bar>", "  </tool_bars>", "  <macros>"]

    def macro(guid, icon_id, text, tip, script):
        return ['    <macro_item guid="%s" bitmap_id="%s">' % (guid, icon_id), loc("button_text", text, 6),
                loc("menu_text", text, 6), loc("tooltip", tip, 6), "      <script>%s</script>" % escape(script),
                "    </macro_item>"]

    for c in cfg["commands"]:
        icon_id = new_id(c["name"] + ".icon")
        out += macro(c["id"], icon_id, c.get("label", c["name"]), c["description"], c.get("left", "! _" + c["name"]))
        if c.get("right"):
            r = c["right"]
            out += macro(new_id(c["name"] + ".right"), icon_id, c.get("label", c["name"]), r["tooltip"], r["macro"])
    out += ["  </macros>", "  <icons>"]

    def icon_xml(guid, light, dark):
        return ['    <icon guid="%s">' % guid, "      <light>", indent(light, 8), "      </light>",
                "      <dark>", indent(dark, 8), "      </dark>", "    </icon>"]

    out += icon_xml(logo_icon, icons.svg("skunk", "light", "Architecture"), icons.svg("skunk", "dark", "Architecture"))
    for c in cfg["commands"]:
        out += icon_xml(new_id(c["name"] + ".icon"), icons.svg(c["icon"], "light", c["section"]), icons.svg(c["icon"], "dark", c["section"]))
    out += ["  </icons>", "  <bitmaps>",
            '    <small_bitmap item_width="16" item_height="16" />',
            '    <normal_bitmap item_width="24" item_height="24" />',
            '    <large_bitmap item_width="32" item_height="32" />',
            "  </bitmaps>", "  <scripts />", "</RhinoUI>", ""]
    return "\n".join(out)


if __name__ == "__main__":
    main()
