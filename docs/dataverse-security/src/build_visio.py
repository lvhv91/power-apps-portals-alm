"""Builds Dataverse-Security-Diagrams.vsdx: a 12-page visual learning guide to the Dataverse security model.

Usage: python3 build_visio.py <output.vsdx>

Pure standard-library Python. Icons are read from ./icons (made by render_icons.js).
Every element is a native Visio shape (rounded cards with shadows, icons, chips,
numbered callouts, polyline connectors with arrowheads) so the drawing stays editable.
Coordinates are given top-left based, in inches, and converted to Visio's bottom-left system.
"""
import math
import os
import sys
import zipfile
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ICON_DIR = os.path.join(HERE, "icons")

# ---------------------------------------------------------------- palette
NAVY, TEAL, AMBER, CORAL, SLATE, GREEN, GRAY = "#17324D", "#0E7C7B", "#F2A93B", "#C8414F", "#5C7FA3", "#3F8F5A", "#6B7686"
INK, WHITE, LIGHT, CANVAS = "#1A2230", "#FFFFFF", "#EEF3F6", "#F7F9FB"
TEAL_T, AMBER_T, CORAL_T, SLATE_T, GREEN_T, NAVY_T = "#DCEFEE", "#FDF0DA", "#F6DDE0", "#E2E9F1", "#DDEEE2", "#DDE3EA"
AMBER_D = "#9A6413"  # readable amber for text on white
PT = 1 / 72.0
TOTAL_PAGES = 12
SRC = "Source: Microsoft Learn › Power Platform admin › Security (wp-security-cds, modernized-business-units-security, manage-group-teams, hierarchy-security, field-level-security)"


class Doc:
    def __init__(self):
        self.images = {}  # icon name -> media file name

    def media(self, icon, bg):
        key = (icon, (bg or WHITE).upper())
        if key not in self.images:
            self.images[key] = f"image{len(self.images) + 1}.png"
        return self.images[key]


class Page:
    def __init__(self, doc, num, name, w=17.0, h=11.0):
        self.doc, self.num, self.name, self.w, self.h = doc, num, name, w, h
        self.shapes, self.rels = [], {}
        self.next_id = 1

    def _id(self):
        self.next_id += 1
        return self.next_id - 1

    # ---------------------------------------------------------- geometry
    @staticmethod
    def _rounded(w, h, r):
        r = max(0.0, min(r, w / 2, h / 2))
        if r < 0.005:
            pts = [("MoveTo", 0, 0), ("LineTo", w, 0), ("LineTo", w, h), ("LineTo", 0, h), ("LineTo", 0, 0)]
            return "".join(f'<Row T="{t}" IX="{i+1}"><Cell N="X" V="{x:.4f}"/><Cell N="Y" V="{y:.4f}"/></Row>' for i, (t, x, y) in enumerate(pts))
        b = r * (1 - 1 / math.sqrt(2))
        seq = [("MoveTo", r, 0, None), ("LineTo", w - r, 0, None), ("ArcTo", w, r, b), ("LineTo", w, h - r, None),
               ("ArcTo", w - r, h, b), ("LineTo", r, h, None), ("ArcTo", 0, h - r, b), ("LineTo", 0, r, None), ("ArcTo", r, 0, b)]
        out = []
        for i, (t, x, y, a) in enumerate(seq):
            extra = f'<Cell N="A" V="{a:.5f}"/>' if t == "ArcTo" else ""
            out.append(f'<Row T="{t}" IX="{i+1}"><Cell N="X" V="{x:.4f}"/><Cell N="Y" V="{y:.4f}"/>{extra}</Row>')
        return "".join(out)

    def box(self, x, y, w, h, runs=None, fill=WHITE, line=None, lw=1.0, dash=False, kind="rect", r=0.1,
            align="center", valign="middle", margin=0.1, shadow=False, name=None, fill_trans=0):
        """runs: str or list of (text, size_pt, bold, color[, italic]) tuples."""
        if isinstance(runs, str):
            runs = [(runs, 12, False, INK)]
        runs = runs or []
        sid = self._id()
        X, Y = x + w / 2, self.h - (y + h / 2)
        cells = [
            f'<Cell N="PinX" V="{X:.4f}"/>', f'<Cell N="PinY" V="{Y:.4f}"/>',
            f'<Cell N="Width" V="{w:.4f}"/>', f'<Cell N="Height" V="{h:.4f}"/>',
            f'<Cell N="LocPinX" V="{w/2:.4f}" F="Width*0.5"/>', f'<Cell N="LocPinY" V="{h/2:.4f}" F="Height*0.5"/>',
            '<Cell N="Angle" V="0"/>',
            f'<Cell N="FillForegnd" V="{fill or WHITE}"/>', f'<Cell N="FillPattern" V="{1 if fill else 0}"/>',
            f'<Cell N="FillForegndTrans" V="{fill_trans}"/>',
            f'<Cell N="LineColor" V="{line or WHITE}"/>', f'<Cell N="LinePattern" V="{(2 if dash else 1) if line else 0}"/>',
            f'<Cell N="LineWeight" V="{lw*PT:.5f}"/>',
            f'<Cell N="VerticalAlign" V="{ {"top": 0, "middle": 1, "bottom": 2}[valign] }"/>',
            f'<Cell N="LeftMargin" V="{margin}"/>', f'<Cell N="RightMargin" V="{margin}"/>',
            f'<Cell N="TopMargin" V="{margin*0.6:.3f}"/>', f'<Cell N="BottomMargin" V="{margin*0.6:.3f}"/>',
        ]
        if shadow:
            cells += ['<Cell N="ShdwPattern" V="1"/>', '<Cell N="ShdwForegnd" V="#C9D3DD"/>', '<Cell N="ShdwForegndTrans" V="0.25"/>',
                      '<Cell N="ShapeShdwType" V="1"/>', '<Cell N="ShapeShdwOffsetX" V="0.03"/>', '<Cell N="ShapeShdwOffsetY" V="-0.05"/>',
                      '<Cell N="ShapeShdwBlur" V="0.06"/>']
        chars = "".join(
            f'<Row IX="{i}"><Cell N="Font" V="Calibri"/><Cell N="Color" V="{rr[3]}"/>'
            f'<Cell N="Size" V="{rr[1]*PT:.5f}" U="PT"/><Cell N="Style" V="{(1 if rr[2] else 0) | (2 if len(rr) > 4 and rr[4] else 0)}"/></Row>'
            for i, rr in enumerate(runs))
        para = (f'<Row IX="0"><Cell N="HorzAlign" V="{ {"left": 0, "center": 1, "right": 2}[align] }"/>'
                '<Cell N="SpLine" V="-1.1"/><Cell N="SpAfter" V="0"/></Row>')
        if kind == "ellipse":
            geom = (f'<Section N="Geometry" IX="0"><Cell N="NoFill" V="0"/><Cell N="NoLine" V="0"/>'
                    f'<Row T="Ellipse" IX="1"><Cell N="X" V="{w/2:.4f}"/><Cell N="Y" V="{h/2:.4f}"/>'
                    f'<Cell N="A" V="{w:.4f}"/><Cell N="B" V="{h/2:.4f}"/><Cell N="C" V="{w/2:.4f}"/><Cell N="D" V="{h:.4f}"/></Row></Section>')
        else:
            if kind == "diamond":
                pts = [(w / 2, 0), (w, h / 2), (w / 2, h), (0, h / 2), (w / 2, 0)]
            elif kind == "chevron":
                t = min(0.3, h / 2)
                pts = [(0, 0), (w - t, 0), (w, h / 2), (w - t, h), (0, h), (t, h / 2), (0, 0)]
            else:
                pts = None
            if pts:
                rows = "".join(f'<Row T="{"MoveTo" if i == 0 else "LineTo"}" IX="{i+1}"><Cell N="X" V="{px:.4f}"/><Cell N="Y" V="{py:.4f}"/></Row>'
                               for i, (px, py) in enumerate(pts))
            else:
                rows = self._rounded(w, h, r if kind == "rect" else h / 2)
            geom = f'<Section N="Geometry" IX="0"><Cell N="NoFill" V="0"/><Cell N="NoLine" V="0"/>{rows}</Section>'
        text = "".join(f'<cp IX="{i}"/>{escape(rr[0])}' for i, rr in enumerate(runs))
        nm = f' NameU="{escape(name)}" Name="{escape(name)}"' if name else ""
        self.shapes.append(
            f'<Shape ID="{sid}"{nm} Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0">{"".join(cells)}'
            f'<Section N="Character">{chars}</Section><Section N="Paragraph">{para}</Section>{geom}'
            f'{"<Text>" + text + "</Text>" if runs else ""}</Shape>')
        return sid

    def text(self, x, y, w, h, runs, align="left", valign="top", **kw):
        return self.box(x, y, w, h, runs, fill=None, line=None, align=align, valign=valign, margin=0.02, **kw)

    def line(self, pts, color=GRAY, lw=1.5, dash=False, arrow=True, begin_arrow=False):
        sid = self._id()
        P = [(px, self.h - py) for px, py in pts]
        minx, maxx = min(p[0] for p in P), max(p[0] for p in P)
        miny, maxy = min(p[1] for p in P), max(p[1] for p in P)
        w, h = max(maxx - minx, 0.0001), max(maxy - miny, 0.0001)
        rows = "".join(f'<Row T="{"MoveTo" if i == 0 else "LineTo"}" IX="{i+1}"><Cell N="X" V="{px-minx:.4f}"/><Cell N="Y" V="{py-miny:.4f}"/></Row>'
                       for i, (px, py) in enumerate(P))
        self.shapes.append(
            f'<Shape ID="{sid}" NameU="Connector" Name="Connector" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0">'
            f'<Cell N="PinX" V="{minx+w/2:.4f}"/><Cell N="PinY" V="{miny+h/2:.4f}"/>'
            f'<Cell N="Width" V="{w:.4f}"/><Cell N="Height" V="{h:.4f}"/>'
            f'<Cell N="LocPinX" V="{w/2:.4f}"/><Cell N="LocPinY" V="{h/2:.4f}"/><Cell N="Angle" V="0"/>'
            f'<Cell N="LineColor" V="{color}"/><Cell N="LinePattern" V="{2 if dash else 1}"/>'
            f'<Cell N="LineWeight" V="{lw*PT:.5f}"/><Cell N="FillPattern" V="0"/><Cell N="Rounding" V="0.08"/>'
            f'<Cell N="EndArrow" V="{13 if arrow else 0}"/><Cell N="BeginArrow" V="{13 if begin_arrow else 0}"/>'
            f'<Cell N="EndArrowSize" V="1"/><Cell N="BeginArrowSize" V="1"/>'
            f'<Section N="Geometry" IX="0"><Cell N="NoFill" V="1"/><Cell N="NoLine" V="0"/>{rows}</Section></Shape>')
        return sid

    def image(self, icon, x, y, w, h, bg=None):
        sid = self._id()
        target = self.doc.media(icon, bg)
        rid = self.rels.setdefault(target, f"rId{len(self.rels) + 1}")
        X, Y = x + w / 2, self.h - (y + h / 2)
        self.shapes.append(
            f'<Shape ID="{sid}" NameU="Icon" Name="Icon" Type="Foreign" LineStyle="0" FillStyle="0" TextStyle="0">'
            f'<Cell N="PinX" V="{X:.4f}"/><Cell N="PinY" V="{Y:.4f}"/><Cell N="Width" V="{w:.4f}"/><Cell N="Height" V="{h:.4f}"/>'
            f'<Cell N="LocPinX" V="{w/2:.4f}"/><Cell N="LocPinY" V="{h/2:.4f}"/><Cell N="Angle" V="0"/>'
            f'<Cell N="ImgOffsetX" V="0"/><Cell N="ImgOffsetY" V="0"/><Cell N="ImgWidth" V="{w:.4f}"/><Cell N="ImgHeight" V="{h:.4f}"/>' +
            (f'<Cell N="FillForegnd" V="{bg}"/><Cell N="FillPattern" V="1"/><Cell N="LinePattern" V="0"/>'
             if bg else '<Cell N="LinePattern" V="0"/><Cell N="FillPattern" V="0"/>') +
            f'<ForeignData ForeignType="Bitmap" CompressionType="PNG"><Rel r:id="{rid}"/></ForeignData></Shape>')
        return sid

    # ---------------------------------------------------------- composites
    def icon(self, name, x, y, d, fill):
        self.box(x, y, d, d, None, fill=fill, kind="ellipse", name="Icon circle")
        p = d * 0.24
        self.image(name, x + p, y + p, d - 2 * p, d - 2 * p, bg=fill)

    def badge(self, n, x, y, fill=AMBER, tc=INK, d=0.4):
        self.box(x, y, d, d, [(str(n), 12, True, tc)], fill=fill, kind="ellipse", line=WHITE, lw=1.5, margin=0, name="Callout number")

    def chip(self, t, x, y, w, h=0.36, fill=TEAL, tc=WHITE, size=10, bold=True, line=None):
        self.box(x, y, w, h, [(t, size, bold, tc)], fill=fill, kind="pill", line=line, margin=0.05, name="Chip")

    def card(self, x, y, w, h, title=None, body=None, icon=None, accent=TEAL, fill=WHITE, line=None,
             title_size=14, body_size=11, shadow=True, name="Card"):
        self.box(x, y, w, h, None, fill=fill, line=line, shadow=shadow, r=0.12, name=name)
        tx = x + 0.2
        if icon:
            self.icon(icon, x + 0.2, y + 0.2, 0.6, accent)
            tx = x + 0.95
        if title:
            self.text(tx, y + 0.22, x + w - tx - 0.15, 0.55, [(title, title_size, True, NAVY)], valign="middle")
        if body:
            by = y + (0.95 if (icon or title) else 0.2)
            self.text(x + 0.22, by, w - 0.42, h - (by - y) - 0.12, [(body, body_size, False, INK)])

    def node(self, x, y, w, h, head, sub=None, fill=TEAL, tc=WHITE, icon=None, icon_fill=None, line=None, lw=1.0, dash=False, shadow=True):
        self.box(x, y, w, h, None, fill=fill, line=line, lw=lw, dash=dash, shadow=shadow, r=0.1, name=head)
        runs = [(head, 13, True, tc)] + ([("\n" + sub, 10, False, tc)] if sub else [])
        if icon:
            d = min(h - 0.2, 0.55)
            self.icon(icon, x + 0.12, y + (h - d) / 2, d, icon_fill or (WHITE if fill != WHITE else TEAL))
            self.text(x + d + 0.22, y, w - d - 0.3, h, runs, valign="middle")
        else:
            self.text(x + 0.05, y, w - 0.1, h, runs, align="center", valign="middle")

    def header(self, title, sub):
        self.text(0.5, 0.3, 13.2, 0.6, [(title, 26, True, NAVY)], valign="middle")
        self.text(0.5, 0.9, 13.2, 0.4, [(sub, 13, False, TEAL)], valign="middle")
        self.chip(f"Dataverse security · {self.num:02d} / {TOTAL_PAGES}", 13.9, 0.42, 2.6, 0.42, fill=NAVY, size=10)

    def takeaway(self, t):
        self.box(0.5, 10.05, 16.0, 0.58, None, fill=TEAL_T, r=0.1, name="Key takeaway")
        self.icon("FaLightbulb", 0.62, 10.12, 0.44, AMBER)
        self.text(1.2, 10.05, 15.2, 0.58, [("Key takeaway   ", 12, True, TEAL), (t, 12, False, INK)], valign="middle")
        self.text(0.5, 10.7, 16.0, 0.22, [(SRC, 7.5, False, GRAY)])

    def xml(self):
        return ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
                '<PageContents xmlns="http://schemas.microsoft.com/office/visio/2012/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
                f'<Shapes>{"".join(self.shapes)}</Shapes></PageContents>')


# ======================================================================= pages
def p_overview(d):
    p = Page(d, 1, "01 Overview")
    p.header("The Dataverse security model at a glance", "Five layers, top to bottom. A user must pass every layer to work with a record or a column.")
    p.icon("FaUser", 0.62, 1.6, 0.7, NAVY)
    p.text(0.45, 2.33, 1.05, 0.3, [("User", 11, True, NAVY)], align="center")
    p.line([(0.97, 2.7), (0.97, 8.75)], color=NAVY, lw=2.5)
    p.icon("FaDatabase", 0.62, 8.85, 0.7, TEAL)
    p.text(0.4, 9.58, 1.15, 0.3, [("Data", 11, True, TEAL)], align="center")
    layers = [
        ("FaSignInAlt", GRAY, "1 · Environment access", "Can I get in? Entra ID sign-in, a license and, if one is set, membership of the environment security group.",
         ["Entra ID", "License", "Env security group", "App users", "Guests"]),
        ("FaUserShield", SLATE, "2 · Security roles", "What can I do, and how far? Privileges per table, each with an access level (depth).",
         ["Privileges", "Access levels", "Role's BU", "Team roles", "Predefined roles"]),
        ("FaSitemap", TEAL, "3 · Business units & ownership", "Which records are in my scope? Every record carries an Owner and an Owning Business Unit.",
         ["BU tree", "Owner", "Owning BU", "Modernized BUs"]),
        ("FaUsers", GREEN, "4 · Teams, sharing & hierarchy", "What else was granted to me? Additive paths to more records.",
         ["Owner teams", "Access teams", "Entra group teams", "Sharing", "Cascading", "Hierarchy"]),
        ("FaLock", AMBER, "5 · Column security", "Which fields can I see? Profiles guard sensitive columns, optionally masked.",
         ["Column profiles", "Masking", "Field sharing"]),
    ]
    for i, (ic, col, t, desc, chips) in enumerate(layers):
        y = 1.6 + i * 1.66
        p.box(1.7, y, 10.8, 1.42, None, fill=WHITE, shadow=True, r=0.14, name=t)
        p.icon(ic, 1.95, y + 0.31, 0.8, col)
        p.text(2.95, y + 0.16, 4.3, 0.42, [(t, 15, True, NAVY)], valign="middle")
        p.text(2.95, y + 0.58, 4.3, 0.8, [(desc, 11, False, INK)])
        for k, c in enumerate(chips):
            cx, cy = 7.55 + (k % 3) * 1.65, y + 0.28 + (k // 3) * 0.48
            p.chip(c, cx, cy, 1.55, 0.38, fill=col if col != AMBER else AMBER, tc=WHITE if col != AMBER else INK)
    p.box(12.85, 1.6, 3.65, 8.06, None, fill=NAVY, r=0.14, shadow=True, name="How it combines")
    p.text(13.1, 1.75, 3.2, 0.45, [("How the layers combine", 15, True, AMBER)], valign="middle")
    rules = [("FaLayerGroup", "Additive", "Each role, team, share and hierarchy path can only add access."),
             ("FaTimes", "No deny", "There is no deny privilege. Remove access by removing the grant."),
             ("FaEyeSlash", "Columns narrow", "Column security is the one layer that hides data inside records you can open."),
             ("FaKey", "Admins bypass", "System Administrator skips role and column checks. Test with real personas.")]
    for k, (ic, h, b) in enumerate(rules):
        y = 2.4 + k * 1.8
        p.icon(ic, 13.1, y, 0.5, TEAL)
        p.text(13.75, y - 0.02, 2.6, 0.35, [(h, 13, True, WHITE)])
        p.text(13.75, y + 0.36, 2.6, 1.3, [(b, 11, False, "#DDE6EE")])
    p.takeaway("Grants are combined within each layer, and the most permissive grant wins. Only column security takes visibility away.")
    return p


def p_bu(d):
    p = Page(d, 2, "02 BU hierarchy & access levels")
    p.header("Business unit hierarchy and access levels", "How far one privilege reaches, for Ana's Salesperson role assigned from the Sales business unit")
    p.box(0.5, 1.55, 10.7, 8.3, None, fill=CANVAS, line=NAVY, lw=1.5, r=0.18, name="Organization scope")
    p.badge(1, 0.68, 1.7, fill=NAVY, tc=WHITE)
    p.text(1.17, 1.7, 4.5, 0.4, [("ORGANIZATION (Global): every BU", 11, True, NAVY)], valign="middle")
    p.box(0.75, 3.45, 4.65, 3.8, None, fill=TEAL_T, line=TEAL, lw=1.5, dash=True, r=0.14, name="Parent-Child scope")
    p.badge(2, 0.9, 6.78, fill=TEAL, tc=WHITE)
    p.text(1.38, 6.78, 4.0, 0.4, [("PARENT: CHILD (Deep): Sales + its child BUs", 10.5, True, TEAL)], valign="middle")
    L = dict(color=GRAY, lw=1.25, arrow=False)
    p.node(4.35, 1.95, 2.9, 0.9, "Contoso", "Root business unit", fill=NAVY, icon="FaBuilding", icon_fill=TEAL)
    p.node(0.95, 3.8, 2.4, 0.95, "Sales", "Business unit", fill=TEAL, line=AMBER, lw=4)
    p.node(5.75, 3.8, 2.4, 0.95, "Service", "Business unit", fill=TEAL)
    p.node(8.45, 3.8, 2.4, 0.95, "Finance", "Business unit", fill=TEAL)
    p.node(0.95, 5.6, 2.0, 0.9, "Sales EMEA", "Child BU", fill=WHITE, tc=NAVY, line=TEAL)
    p.node(3.15, 5.6, 2.0, 0.9, "Sales Americas", "Child BU", fill=WHITE, tc=NAVY, line=TEAL)
    p.node(5.75, 5.6, 2.4, 0.9, "Service Tier 2", "Child BU", fill=WHITE, tc=NAVY, line=GRAY)
    p.line([(5.8, 2.85), (5.8, 3.35), (2.15, 3.35), (2.15, 3.8)], **L)
    p.line([(5.8, 3.35), (9.65, 3.35), (9.65, 3.8)], **L)
    p.line([(5.8, 3.35), (6.95, 3.35), (6.95, 3.8)], **L)
    p.line([(2.15, 4.75), (2.15, 5.15), (1.95, 5.15), (1.95, 5.6)], **L)
    p.line([(2.15, 5.15), (4.15, 5.15), (4.15, 5.6)], **L)
    p.line([(6.95, 4.7), (6.95, 5.6)], **L)
    p.badge(3, 3.45, 3.83)
    p.text(3.92, 3.83, 1.45, 0.9, [("BUSINESS UNIT (Local): Sales only", 10.5, True, AMBER_D)])
    p.box(0.95, 7.65, 4.45, 1.0, None, fill=AMBER_T, line=AMBER, lw=1.5, shadow=True, name="User Ana")
    p.icon("FaUser", 1.08, 7.85, 0.6, AMBER)
    p.text(1.8, 7.65, 3.5, 1.0, [("Ana Silva", 13, True, INK), ("\nUser in Sales · Salesperson role assigned from Sales", 10.5, False, INK)], valign="middle")
    p.line([(0.95, 8.15), (0.62, 8.15), (0.62, 4.27), (0.95, 4.27)], color=AMBER, lw=2, dash=True)
    p.box(5.75, 7.65, 5.1, 1.0, None, fill=WHITE, line=AMBER, lw=1.25, name="User scope")
    p.badge(4, 5.9, 7.95)
    p.text(6.4, 7.65, 4.35, 1.0, [("USER (Basic): ", 10.5, True, AMBER_D),
                                   ("only records Ana or her teams own, or that are shared with her, in any BU", 10.5, False, INK)], valign="middle")
    p.text(0.95, 8.9, 10, 0.8, [("Modernized BUs: Ana could live in the root BU. Scope is still measured from Sales, the BU the role was assigned from.", 11, False, GRAY, True)])
    p.box(11.55, 1.55, 4.95, 8.3, None, fill=WHITE, shadow=True, r=0.14, name="Legend")
    p.text(11.8, 1.7, 4.5, 0.45, [("Access levels (privilege depth)", 15, True, NAVY)], valign="middle")
    rows = [(None, "None", "No access to the table, not even own records.", WHITE, GRAY, False, 1.5),
            (4, "User · Basic", "Records owned by the user or their teams, or shared with them.", AMBER_T, AMBER, False, 1.5),
            (3, "Business Unit · Local", "All records whose Owning BU is the role's BU.", TEAL, AMBER, False, 3.5),
            (2, "Parent: Child · Deep", "The role's BU plus every BU below it.", TEAL_T, TEAL, True, 1.5),
            (1, "Organization · Global", "All records in the environment.", CANVAS, NAVY, False, 1.5)]
    for i, (n, h, dsc, f, ln, ds, lw) in enumerate(rows):
        y = 2.35 + i * 1.42
        p.box(11.8, y, 0.75, 0.75, None, fill=f, line=ln, lw=lw, dash=ds, r=0.08, name="Swatch")
        if n:
            p.badge(n, 12.35, y - 0.12, fill=AMBER if n in (3, 4) else (TEAL if n == 2 else NAVY), tc=INK if n in (3, 4) else WHITE, d=0.34)
        p.text(12.75, y - 0.04, 3.6, 0.35, [(h, 13, True, NAVY)])
        p.text(12.75, y + 0.31, 3.6, 0.9, [(dsc, 11, False, INK)])
    p.text(11.8, 9.3, 4.5, 0.5, [("Roles combine: the deepest level across a user's roles wins.", 11, True, TEAL)])
    p.takeaway("An access level is a radius drawn from the BU the role was assigned from. Records are matched on their Owning Business Unit.")
    return p


def p_role(d):
    p = Page(d, 3, "03 Security role anatomy")
    p.header("Anatomy of a security role", "A role is a grid: tables × privileges, and every cell holds an access level. Example role: Salesperson")
    p.box(0.5, 1.55, 10.6, 5.75, None, fill=WHITE, shadow=True, r=0.14, name="Role grid")
    privs = ["Create", "Read", "Write", "Delete", "Append", "Append To", "Assign", "Share"]
    rows = [("Account", "UBUUBBUU"), ("Contact", "UBUUBBUU"), ("Opportunity", "UPUUUUUU"), ("Case", "-O------"), ("Invoice (custom)", "-B------")]
    lvl = {"U": (AMBER, INK), "B": (SLATE, WHITE), "P": (TEAL, WHITE), "O": (NAVY, WHITE)}
    for j, pr in enumerate(privs):
        p.text(2.75 + j * 1.0, 1.75, 1.0, 0.45, [(pr, 11, True, NAVY)], align="center", valign="bottom")
    for i, (t, code) in enumerate(rows):
        y = 2.3 + i * 0.85
        if i % 2 == 0:
            p.box(0.7, y, 10.2, 0.85, None, fill=CANVAS, r=0.06, name="Row band")
        p.text(0.9, y, 1.9, 0.85, [(t, 13, True, NAVY)], valign="middle")
        for j, c in enumerate(code):
            cx, cy = 2.75 + j * 1.0 + 0.25, y + 0.175
            if c == "-":
                p.box(cx, cy, 0.5, 0.5, None, fill=WHITE, line=GRAY, lw=0.75, kind="ellipse")
            else:
                p.box(cx, cy, 0.5, 0.5, [(c, 12, True, lvl[c][1])], fill=lvl[c][0], kind="ellipse", margin=0)
    for k, (c, l) in enumerate([("-", "None"), ("U", "User"), ("B", "Business Unit"), ("P", "Parent: Child"), ("O", "Organization")]):
        x = 0.9 + k * 2.0
        if c == "-":
            p.box(x, 6.72, 0.36, 0.36, None, fill=WHITE, line=GRAY, lw=0.75, kind="ellipse")
        else:
            p.box(x, 6.72, 0.36, 0.36, [(c, 10, True, lvl[c][1])], fill=lvl[c][0], kind="ellipse", margin=0)
        p.text(x + 0.45, 6.72, 1.5, 0.36, [(l, 11, False, INK)], valign="middle")
    props = [("FaSitemap", TEAL, "Role's business unit", "Each assignment comes from a BU. That BU anchors every access level in the role."),
             ("FaUsers", GREEN, "Member's privilege inheritance", "Team privileges only, or Direct User (Basic) access level and team privileges."),
             ("FaCogs", SLATE, "Miscellaneous privileges", "Feature rights such as Export to Excel, Bulk delete or Act on behalf of another user.")]
    for k, (ic, col, h, b) in enumerate(props):
        p.card(0.5 + k * 3.6, 7.55, 3.4, 2.3, h, b, icon=ic, accent=col, title_size=13)
    p.box(11.45, 1.55, 5.05, 8.3, None, fill=NAVY, shadow=True, r=0.14, name="Privileges")
    p.text(11.7, 1.7, 4.6, 0.45, [("The eight record privileges", 15, True, AMBER)], valign="middle")
    expl = [("C", "Create", "Add new rows of the table."), ("R", "Read", "Open and see rows."), ("W", "Write", "Change rows."),
            ("D", "Delete", "Remove rows."), ("A", "Append", "Attach this row to another, e.g. a note to an opportunity."),
            ("AT", "Append To", "Let other rows be attached to this one, e.g. the opportunity."),
            ("As", "Assign", "Give ownership to another user or team."), ("S", "Share", "Grant others access to a row you can access.")]
    for k, (ab, h, b) in enumerate(expl):
        y = 2.3 + k * 0.93
        p.box(11.7, y, 0.58, 0.58, [(ab, 11, True, NAVY)], fill=WHITE, kind="ellipse", margin=0)
        p.text(12.45, y - 0.04, 3.9, 0.32, [(h, 12, True, WHITE)])
        p.text(12.45, y + 0.27, 3.9, 0.6, [(b, 10.5, False, "#DDE6EE")])
    p.takeaway("Read a role row by row: \"Salesperson can read every account in their BU, but only edit, delete, assign and share the ones they own.\"")
    return p


def p_classic_modern(d):
    p = Page(d, 4, "04 Classic vs modernized BUs")
    p.header("Classic (hierarchical) vs. modernized (matrix) business units",
             "Turning on Record ownership across business units moves you from the left model to the right one")
    for i, modern in enumerate([False, True]):
        x0 = 0.5 + i * 8.25
        p.box(x0, 1.55, 7.75, 8.3, None, fill=WHITE, shadow=True, r=0.16, name="Panel")
        p.chip("Modernized · matrix" if modern else "Classic · hierarchical", x0 + 0.25, 1.75, 3.1, 0.48, fill=TEAL if modern else GRAY, size=12)
        p.node(x0 + 2.55, 2.5, 2.65, 0.9, "Root BU", "Ana lives here" if modern else None, fill=NAVY, icon="FaBuilding", icon_fill=TEAL)
        for j, (bu, ok) in enumerate([("Sales BU", True), ("Service BU", modern)]):
            bx = x0 + 0.25 + j * 3.8
            p.box(bx, 4.2, 3.45, 2.8, None, fill=TEAL_T if ok else CANVAS, line=TEAL if ok else GRAY, lw=1.25, r=0.12, name=bu)
            p.text(bx + 0.18, 4.28, 3.0, 0.38, [(bu, 13, True, NAVY)], valign="middle")
            who = (f"Ana's role from {bu.split()[0]}" if modern else ("Ana · role from Sales" if j == 0 else "Ben · role from Service"))
            p.chip(who, bx + 0.2, 4.78, 3.05, 0.42, fill=AMBER, tc=INK, size=10.5)
            p.box(bx + 0.2, 5.35, 3.05, 0.5, [("Default team: all users in this BU", 10, False, GRAY)], fill=WHITE, line=GRAY, lw=0.5, dash=True, r=0.08)
            for k in range(2):
                rx = bx + 0.2 + k * 1.58
                if ok:
                    p.box(rx, 6.15, 1.47, 0.6, None, fill=TEAL, r=0.08)
                    p.image("FaFileAlt", rx + 0.12, 6.27, 0.34, 0.34, bg=TEAL)
                    p.text(rx + 0.5, 6.15, 0.95, 0.6, [(f"Account {k+1}", 10, True, WHITE)], valign="middle")
                else:
                    p.box(rx, 6.15, 1.47, 0.6, None, fill=WHITE, line=GRAY, lw=0.75, r=0.08)
                    p.box(rx + 0.1, 6.24, 0.42, 0.42, None, fill=GRAY, kind="ellipse")
                    p.image("FaLock", rx + 0.19, 6.33, 0.24, 0.24, bg=GRAY)
                    p.text(rx + 0.55, 6.15, 0.9, 0.6, [("No access", 10, True, GRAY)], valign="middle")
        if modern:
            p.line([(x0 + 3.2, 3.4), (x0 + 1.95, 4.2)], color=AMBER, lw=2.5)
            p.line([(x0 + 4.55, 3.4), (x0 + 5.8, 4.2)], color=AMBER, lw=2.5)
            p.text(x0 + 0.3, 3.5, 2.3, 0.6, [("role assigned from Sales", 10, True, AMBER_D)], align="right")
            p.text(x0 + 5.25, 3.5, 2.4, 0.6, [("role assigned from Service", 10, True, AMBER_D)])
            note = ("New account: the Owning Business Unit is picked on create (Sales or Service). It stays there when the owner changes, "
                    "if AlwaysMoveRecordToOwnerBusinessUnit = false.")
            pts = ["Users can sit in any BU, often the root", "Roles from several BUs, each scoping that BU's data",
                   "Owner and Owning BU can differ", "Often driven by one Entra group team per BU (page 07)"]
            col = TEAL
        else:
            p.line([(x0 + 3.2, 3.4), (x0 + 1.95, 4.2)], color=GRAY, lw=1.25, arrow=False)
            p.line([(x0 + 4.55, 3.4), (x0 + 5.8, 4.2)], color=GRAY, lw=1.25, arrow=False)
            note = "Assign Ana's account to Ben: the record moves to Service with him, and Sales users with BU-level access lose it."
            pts = ["Users get roles only from their own BU", "Owning BU always equals the owner's BU",
                   "Cross-BU access needs owner teams or sharing", "Moving a user to another BU moves their records"]
            col = CORAL
        p.box(x0 + 0.25, 7.2, 7.25, 0.85, [(note, 11, False, INK)], fill=WHITE, line=col, lw=1.25, align="left", r=0.1, margin=0.15)
        for k, t in enumerate(pts):
            y = 8.28 + k * 0.38
            p.box(x0 + 0.35, y + 0.08, 0.2, 0.2, None, fill=col, kind="ellipse")
            p.text(x0 + 0.7, y, 6.7, 0.36, [(t, 12, False, INK)], valign="middle")
    p.takeaway("Classic BUs tie a user's data reach to their own BU. Modernized BUs tie it to the BUs their roles come from.")
    return p


def p_teams(d):
    p = Page(d, 5, "05 Teams")
    p.header("Teams: four ways to group access", "Assign roles and records to teams, not individuals. Membership then drives access.")
    teams = [("FaBuilding", SLATE, "Default BU team", "created with every BU", "Yes", "Yes", "Automatic: always every user in the BU. Can't be edited.", "Give a whole BU a role in one step"),
             ("FaUsers", TEAL, "Owner team", "team type: Owner", "Yes", "Yes", "Added and removed manually in Dataverse.", "Shared ownership of records by a group"),
             ("FaUserFriends", AMBER, "Access team", "user-created or system-managed", "No", "No", "Manual, or per record from an access team template.", "Ad-hoc collaboration on specific records"),
             ("FaIdBadge", GREEN, "Entra group team", "Security or Microsoft 365 group", "Yes", "Yes", "Synced from the Entra group when users access the environment.", "Role assignment governed in Entra ID")]
    for i, (ic, col, t, sub, owns, roles, mem, use) in enumerate(teams):
        x = 0.5 + i * 4.05
        p.box(x, 1.55, 3.85, 4.35, None, fill=WHITE, shadow=True, r=0.14, name=t)
        p.icon(ic, x + 0.22, 1.75, 0.75, col)
        p.text(x + 1.1, 1.75, 2.65, 0.42, [(t, 15, True, NAVY)], valign="middle")
        p.text(x + 1.1, 2.15, 2.65, 0.35, [(sub, 10, False, GRAY, True)], valign="middle")
        for r_, (k, v) in enumerate([("Owns records", owns), ("Has security roles", roles)]):
            y = 2.8 + r_ * 0.5
            p.text(x + 0.25, y, 2.2, 0.4, [(k, 11.5, False, INK)], valign="middle")
            p.chip(v, x + 2.75, y + 0.02, 0.85, 0.36, fill=GREEN if v.startswith("Yes") else CORAL, size=10.5)
        p.text(x + 0.25, 3.9, 3.4, 0.3, [("Membership", 11, True, NAVY)])
        p.text(x + 0.25, 4.2, 3.4, 0.75, [(mem, 10.5, False, INK)])
        p.box(x + 0.2, 5.05, 3.45, 0.65, [(use, 10.5, True, col if col != AMBER else AMBER_D)], fill=CANVAS, r=0.08, margin=0.12)
    p.text(0.5, 5.98, 16, 0.3, [("Entra group teams behave like owner teams. Their type follows the Entra group type: Security or Microsoft 365.", 10, False, GRAY, True)])
    p.text(0.5, 6.35, 16, 0.4, [("Member's privilege inheritance: a setting on the security role assigned to an owner or group team", 14, True, NAVY)])
    for i, direct in enumerate([False, True]):
        x0 = 0.5 + i * 8.1
        p.box(x0, 6.85, 7.9, 3.0, None, fill=WHITE, shadow=True, r=0.14, name="Inheritance")
        p.text(x0 + 0.25, 6.95, 7.4, 0.4, [("Direct User (Basic) access level and team privileges" if direct else "Team privileges only", 13, True, TEAL if direct else SLATE)], valign="middle")
        p.node(x0 + 0.25, 7.5, 1.75, 0.65, "Ana", None, fill=AMBER_T, tc=INK, icon="FaUser", icon_fill=AMBER, shadow=False)
        p.node(x0 + 2.75, 7.5, 2.05, 0.65, "Sales team", None, fill=GREEN, icon="FaUsers", icon_fill=WHITE, shadow=False)
        p.box(x0 + 5.5, 7.5, 2.15, 0.65, [("Salesperson role", 11, True, WHITE)], fill=SLATE, r=0.1)
        p.line([(x0 + 2.0, 7.82), (x0 + 2.75, 7.82)], color=GRAY)
        p.text(x0 + 2.0, 7.5, 0.75, 0.3, [("member", 9, False, GRAY)], align="center")
        p.line([(x0 + 4.8, 7.82), (x0 + 5.5, 7.82)], color=GRAY)
        for k, (lab, ok) in enumerate([("Record owned by Sales team", True), ("Record Ana creates and owns", direct)]):
            rx = x0 + 0.25 + k * 3.8
            p.box(rx, 8.45, 3.6, 0.6, None, fill=GREEN_T if ok else CORAL_T, line=GREEN if ok else CORAL, r=0.1)
            p.icon("FaCheck" if ok else "FaTimes", rx + 0.1, 8.53, 0.44, GREEN if ok else CORAL)
            p.text(rx + 0.65, 8.45, 2.9, 0.6, [(lab, 11, True, INK)], valign="middle")
        msg = ("Ana gets the role's User-level privileges for herself, so she can create and own records with no role of her own."
               if direct else "Ana acts only through the team. To create records she owns, she needs her own role.")
        p.text(x0 + 0.25, 9.15, 7.4, 0.6, [(msg, 10.5, False, INK)])
    p.takeaway("Owner and Entra group teams own records and hold roles. Access teams only receive shares. The default team mirrors its BU.")
    return p


def p_entra_sync(d):
    p = Page(d, 6, "06 Entra group team sync")
    p.header("Microsoft Entra group teams: how membership syncs", "Swimlanes show who does what. Numbers follow the lifecycle from creating a group to removing a user.")
    lanes = [("Microsoft Entra ID", "FaCloud", SLATE, SLATE_T, 1.55, 2.3), ("Environment gate", "FaSignInAlt", GRAY, CANVAS, 3.85, 2.0),
             ("Dataverse", "FaDatabase", TEAL, TEAL_T, 5.85, 4.0)]
    for name, ic, col, tint, y, h in lanes:
        p.box(0.5, y, 12.55, h, None, fill=tint, line=WHITE, lw=2, r=0.04, name=name + " lane")
        p.box(0.5, y, 1.65, h, None, fill=col, r=0.04)
        p.icon(ic, 1.0, y + h / 2 - 0.6, 0.62, NAVY)
        p.text(0.55, y + h / 2 + 0.1, 1.55, 0.7, [(name, 11, True, WHITE)], align="center")
    cols = [2.35, 4.5, 6.65, 8.8, 10.95]
    W = 1.95

    def step(n, c, y, h, title, body, col=TEAL, dash=False):
        x = cols[c]
        p.box(x, y, W, h, None, fill=WHITE, line=col if dash else None, dash=dash, lw=1.25, shadow=not dash, r=0.12, name=title)
        p.badge(n, x - 0.12, y - 0.14, fill=col, tc=WHITE if col != AMBER else INK, d=0.38)
        p.text(x + 0.15, y + 0.12, W - 0.25, 0.35, [(title, 11.5, True, NAVY)])
        p.text(x + 0.15, y + 0.45, W - 0.25, h - 0.5, [(body, 9.5, False, INK)])
    step(1, 0, 2.05, 1.4, "Create Entra group", "Security or Microsoft 365 group. Membership: Assigned or Dynamic User.", SLATE)
    step(2, 0, 6.3, 1.4, "Create group team", "Link the Entra group and pick a membership type.")
    step(3, 1, 6.3, 1.4, "Assign security role", "Use Direct User (Basic) inheritance if members must own records.")
    step(4, 1, 4.2, 1.35, "Gate the environment", "If a security group gates the environment, add this group to it. Users need a license.", GRAY)
    step(5, 2, 2.05, 1.4, "Add Ana to the group", "Through HR provisioning, access reviews or by hand.", SLATE)
    step(6, 2, 6.3, 1.4, "Ana signs in", "User created just in time. Team membership and roles are derived at run time.")
    step(7, 3, 2.05, 1.4, "Remove Ana", "She leaves the Entra group.", SLATE)
    step(8, 3, 6.3, 1.4, "Next sign-in", "Ana is removed from the team and loses its access.")
    step(9, 4, 6.3, 1.75, "Optional: scheduled sync", "A scheduled flow calls SyncGroupMembersToTeam to refresh members without waiting for sign-in. Only users already in Dataverse sync.", AMBER, dash=True)
    c = lambda i: cols[i] + W / 2
    p.line([(c(0), 3.45), (c(0), 6.16)], color=TEAL, lw=1.75)
    p.line([(cols[0] + W, 7.0), (cols[1] - 0.14, 7.0)], color=TEAL, lw=1.75)
    p.line([(c(1), 6.3), (c(1), 5.55)], color=TEAL, lw=1.75)
    p.line([(cols[1] + W, 4.87), (c(2) - 0.35, 4.87), (c(2) - 0.35, 3.45)], color=TEAL, lw=1.75)
    p.line([(c(2) + 0.35, 3.45), (c(2) + 0.35, 6.16)], color=TEAL, lw=1.75)
    p.line([(cols[2] + W, 7.0), (cols[3] - 0.1, 7.0), (cols[3] - 0.1, 2.75), (cols[3] - 0.01, 2.75)], color=GRAY, lw=1.5, dash=True)
    p.text(cols[2] + W + 0.02, 7.05, 0.7, 0.3, [("later", 9, True, GRAY, True)])
    p.line([(c(3), 3.45), (c(3), 6.16)], color=TEAL, lw=1.75)
    p.line([(cols[3] + W, 7.0), (cols[4] - 0.14, 7.0)], color=AMBER, lw=1.5, dash=True)
    p.box(2.35, 8.2, 10.55, 1.5, None, fill=WHITE, r=0.12, shadow=True, name="Effective access")
    p.text(2.55, 8.28, 10.2, 0.38, [("At run time Dataverse adds up Ana's effective access from:", 12, True, NAVY)], valign="middle")
    for k, (t, col) in enumerate([("Roles assigned directly to Ana", AMBER), ("Roles of her Entra group teams", GREEN), ("Roles of her owner teams", TEAL), ("BU tree and access levels", NAVY)]):
        p.chip(t, 2.55 + k * 2.6, 8.85, 2.45, 0.5, fill=col, tc=INK if col == AMBER else WHITE, size=10.5)
    p.box(13.35, 1.55, 3.15, 8.3, None, fill=NAVY, shadow=True, r=0.14, name="Membership types")
    p.text(13.55, 1.7, 2.8, 0.6, [("Membership type → who's in the team", 13, True, AMBER)])
    mt = [("Members and guests", "Member and guest users from the group's Members"), ("Members", "Only member users from the group's Members"),
          ("Owners", "Member users from the group's Owners"), ("Guests", "Only guest users from the group's Members")]
    for k, (h, b) in enumerate(mt):
        y = 2.45 + k * 1.05
        p.chip(h, 13.55, y, 2.75, 0.38, fill=TEAL, size=10.5)
        p.text(13.6, y + 0.43, 2.7, 0.55, [(b, 10, False, "#DDE6EE")])
    notes = ["One group can back up to four teams, one per membership type.", "The membership type can't be changed after creation.",
             "Dynamic Device groups aren't supported."]
    for k, t in enumerate(notes):
        y = 6.85 + k * 0.95
        p.box(13.6, y + 0.07, 0.18, 0.18, None, fill=AMBER, kind="ellipse")
        p.text(13.9, y, 2.45, 0.9, [(t, 10, False, WHITE)])
    p.takeaway("Entra ID owns who's in the team. Dataverse owns what the team can do. Removing someone from the group removes their access at next sign-in.")
    return p


def p_pattern(d):
    p = Page(d, 7, "07 Reference pattern")
    p.header("Reference pattern: modernized BUs + one Entra group team per BU",
             "Users stay in the root BU. Entra group membership decides which business units' data they reach.")
    heads = [(0.5, 1.9, "Users"), (3.0, 3.0, "Microsoft Entra groups"), (6.85, 3.85, "Dataverse group teams (in root BU)"), (11.6, 4.9, "Business units and data")]
    for x, w, t in heads:
        p.text(x, 1.55, w, 0.4, [(t, 13, True, NAVY)], valign="middle")
    users = [("Ana", 2.6), ("Ben", 4.6), ("Chloe", 6.6)]
    for n, y in users:
        p.node(0.5, y, 1.9, 0.7, n, None, fill=AMBER_T, tc=INK, icon="FaUser", icon_fill=AMBER)
    groups = [("SG-Sales-EMEA", 2.45), ("SG-Service", 4.45), ("SG-Finance", 6.45)]
    for n, y in groups:
        p.node(3.0, y, 3.0, 1.0, n, "Entra security group", fill=SLATE, icon="FaCloud", icon_fill=NAVY)
    teams = [("Sales EMEA team", "Salesperson · from Sales EMEA", 2.3), ("Service team", "Service Rep · from Service", 4.3), ("Finance team", "Finance User · from Finance", 6.3)]
    for n, role, y in teams:
        p.box(6.85, y, 3.85, 1.3, None, fill=WHITE, shadow=True, r=0.12, name=n)
        p.icon("FaIdBadge", 7.0, y + 0.18, 0.55, GREEN)
        p.text(7.7, y + 0.13, 2.9, 0.4, [(n, 12.5, True, NAVY)], valign="middle")
        p.chip(role, 7.0, y + 0.8, 3.55, 0.36, fill=AMBER, tc=INK, size=10)
    p.node(11.6, 1.95, 4.9, 0.55, "Contoso (root BU)", None, fill=NAVY, shadow=False)
    p.line([(11.9, 2.5), (11.9, 6.95)], color=GRAY, lw=1.25, arrow=False)
    bus = [("Sales EMEA", 2.45), ("Service", 4.45), ("Finance", 6.45)]
    for n, y in bus:
        p.line([(11.9, y + 0.5), (12.2, y + 0.5)], color=GRAY, lw=1.25, arrow=False)
        p.box(12.2, y, 4.3, 1.0, None, fill=TEAL_T, line=TEAL, r=0.1, name=n)
        p.text(12.35, y, 1.6, 1.0, [(n, 12, True, NAVY)], valign="middle")
        for k in range(2):
            p.box(13.95 + k * 1.22, y + 0.25, 1.12, 0.5, [(f"Record {k+1}", 9.5, True, WHITE)], fill=TEAL, r=0.08, margin=0.02)
    p.line([(2.4, 2.95), (3.0, 2.95)], color=AMBER, lw=2)
    p.line([(2.4, 3.1), (2.7, 3.1), (2.7, 4.85), (3.0, 4.85)], color=AMBER, lw=2)
    p.line([(2.4, 4.95), (3.0, 5.05)], color=AMBER, lw=2)
    p.line([(2.4, 6.95), (3.0, 6.95)], color=AMBER, lw=2)
    p.text(0.5, 7.4, 2.4, 0.5, [("Ana is in two groups: matrix access", 10, True, AMBER_D, True)])
    for _, y in groups:
        p.line([(6.0, y + 0.5), (6.85, y + 0.45)], color=GREEN, lw=2)
    p.text(6.0, 2.12, 0.85, 0.3, [("syncs", 9, True, GREEN)], align="center")
    for (_, _, y), (_, by) in zip(teams, bus):
        p.line([(10.7, y + 0.65), (11.4, y + 0.65), (11.4, by + 0.25), (12.2, by + 0.25)], color=AMBER, lw=1.75, dash=True)
    p.text(10.72, 2.0, 0.9, 0.3, [("scopes", 9, True, AMBER_D)], align="center")
    steps = [("Create an Entra security group for each BU", "e.g. SG-Sales-EMEA, SG-Service, SG-Finance"),
             ("Create a Dataverse group team for each group", "Teams and users can stay in the root BU"),
             ("Assign that BU's security role to the team", "Pick the BU when assigning: it anchors data scope"),
             ("Add users to groups", "Add a user to several groups for matrix access")]
    for k, (h, b) in enumerate(steps):
        x = 0.5 + k * 4.05
        p.box(x, 8.05, 3.85, 1.8, None, fill=WHITE, shadow=True, r=0.12, name=h)
        p.badge(k + 1, x + 0.2, 8.2, fill=TEAL, tc=WHITE, d=0.45)
        p.text(x + 0.8, 8.15, 2.95, 0.7, [(h, 12, True, NAVY)], valign="middle")
        p.text(x + 0.25, 8.95, 3.4, 0.8, [(b, 10.5, False, INK)])
    p.takeaway("Entra groups decide who is in, team roles decide what they can do, and each role's BU decides which data they reach. Prerequisite: turn on modernized BUs.")
    return p


def p_sharing(d):
    p = Page(d, 8, "08 Sharing, access teams, cascading")
    p.header("Sharing, access teams and cascading", "Three ways access spreads to specific records beyond roles and ownership")
    for k, (t, ic, col) in enumerate([("Sharing", "FaShareAlt", AMBER), ("Access team templates", "FaClipboardList", GREEN), ("Cascading behavior", "FaCodeBranch", SLATE)]):
        x = 0.5 + k * 5.4
        p.box(x, 1.55, 5.2, 8.3, None, fill=WHITE, shadow=True, r=0.14, name=t)
        p.icon(ic, x + 0.22, 1.72, 0.62, col)
        p.text(x + 1.0, 1.72, 4.0, 0.62, [(t, 15, True, NAVY)], valign="middle")

    def bullets(x, y, items, col):
        for k, t in enumerate(items):
            yy = y + k * 0.62
            p.box(x, yy + 0.08, 0.18, 0.18, None, fill=col, kind="ellipse")
            p.text(x + 0.3, yy, 4.4, 0.6, [(t, 10.5, False, INK)])
    # Sharing
    x = 0.5
    p.node(x + 0.25, 2.75, 2.1, 1.0, "Opportunity", "#1042 · owner Ana", fill=NAVY, icon="FaFileAlt", icon_fill=TEAL)
    p.node(x + 3.05, 2.5, 1.9, 0.6, "Ben", None, fill=AMBER_T, tc=INK, icon="FaUser", icon_fill=AMBER, shadow=False)
    p.node(x + 3.05, 3.55, 1.9, 0.6, "Bid team", None, fill=AMBER_T, tc=INK, icon="FaUsers", icon_fill=AMBER, shadow=False)
    p.line([(x + 2.35, 3.1), (x + 3.05, 2.8)], color=AMBER, lw=2)
    p.line([(x + 2.35, 3.45), (x + 3.05, 3.85)], color=AMBER, lw=2)
    p.chip("Read · Write", x + 3.05, 3.13, 1.9, 0.3, fill=WHITE, tc=AMBER_D, size=9, line=AMBER)
    p.chip("Read · Append", x + 3.05, 4.18, 1.9, 0.3, fill=WHITE, tc=AMBER_D, size=9, line=AMBER)
    p.text(x + 0.25, 4.75, 4.7, 0.35, [("Share rights", 12, True, NAVY)])
    for k, r_ in enumerate(["Read", "Write", "Delete", "Append", "Assign", "Share"]):
        p.chip(r_, x + 0.25 + (k % 3) * 1.55, 5.15 + (k // 3) * 0.45, 1.45, 0.36, fill=AMBER_T, tc=INK, size=10)
    bullets(x + 0.25, 6.3, ["Needs the Share privilege. You can't grant more than you hold.",
                            "The recipient still needs the privilege in a role (at least User level).",
                            "Stored in PrincipalObjectAccess. Heavy sharing slows things down.",
                            "Check Access on the record shows who has access, and why.",
                            "Share with teams rather than many individuals."], AMBER)
    # Access teams
    x = 5.9
    p.box(x + 0.25, 2.55, 4.7, 1.0, None, fill=GREEN_T, line=GREEN, r=0.1)
    p.text(x + 0.4, 2.6, 4.4, 0.9, [("Team template · Account", 12, True, NAVY), ("\nAccess rights: Read, Write, Share", 10.5, False, INK)], valign="middle")
    p.line([(x + 2.6, 3.55), (x + 2.6, 3.85)], color=GREEN, lw=1.75)
    p.box(x + 0.25, 3.85, 4.7, 2.0, None, fill=WHITE, line=GRAY, lw=0.75, r=0.1, name="Form")
    p.box(x + 0.25, 3.85, 4.7, 0.45, [("Account form · Fabrikam", 10.5, True, WHITE)], fill=NAVY, r=0.1, align="left", margin=0.15)
    p.text(x + 0.45, 4.38, 4.3, 0.3, [("Subgrid: Bid team members", 10, True, GRAY)])
    for k, n in enumerate(["Ana Silva", "Ben Okafor"]):
        p.box(x + 0.45, 4.75 + k * 0.48, 4.3, 0.4, None, fill=CANVAS, r=0.06)
        p.text(x + 0.6, 4.75 + k * 0.48, 4.0, 0.4, [(n, 10.5, False, INK)], valign="middle")
    p.line([(x + 2.6, 5.85), (x + 2.6, 6.15)], color=GREEN, lw=1.75)
    p.box(x + 0.25, 6.15, 4.7, 0.65, [("System-managed access team for this record only", 10.5, True, WHITE)], fill=GREEN, r=0.1)
    bullets(x + 0.25, 7.0, ["Enable the table for access teams, then add the template subgrid to the form.",
                            "Members need at least User-level Read, plus privileges matching the template rights.",
                            "Changing a template's rights affects only teams created afterwards.",
                            "User-created access teams can be shared many records."], GREEN)
    # Cascading
    x = 11.3
    p.node(x + 1.4, 2.6, 2.4, 0.7, "Account", "parent record", fill=NAVY, shadow=False)
    kids = ["Contacts", "Opportunities", "Tasks"]
    p.line([(x + 2.6, 3.3), (x + 2.6, 3.55)], color=GRAY, lw=1.25, arrow=False)
    p.line([(x + 0.95, 3.55), (x + 4.25, 3.55)], color=GRAY, lw=1.25, arrow=False)
    for k, n in enumerate(kids):
        cx = x + 0.25 + k * 1.65
        p.line([(cx + 0.7, 3.55), (cx + 0.7, 3.85)], color=GRAY, lw=1.25)
        p.box(cx, 3.85, 1.45, 0.55, [(n, 10.5, True, NAVY)], fill=SLATE_T, line=SLATE, r=0.08)
    p.text(x + 0.25, 4.5, 4.7, 0.5, [("Assign, Share, Unshare and Reparent on the parent can cascade to its children.", 10.5, False, INK, True)])
    beh = [("Cascade All", "every related row"), ("Cascade Active", "active related rows only"),
           ("Cascade User-owned", "rows owned by the same user"), ("Cascade None", "nothing cascades")]
    for k, (h, b) in enumerate(beh):
        y = 5.15 + k * 0.5
        p.chip(h, x + 0.25, y, 1.9, 0.38, fill=SLATE, size=10)
        p.text(x + 2.3, y, 2.7, 0.38, [(b, 10.5, False, INK)], valign="middle")
    bullets(x + 0.25, 7.3, ["Parental: every action cascades. Referential: nothing cascades, and delete only removes the link.",
                            "A table can have only one parental relationship.",
                            "Switching Share or Reparent to Cascade None runs an inherited-access cleanup job."], SLATE)
    p.takeaway("Use roles and BUs for the norm, and sharing, access teams and cascading for exceptions. Each extra share costs storage and query time.")
    return p


def p_hierarchy(d):
    p = Page(d, 9, "09 Hierarchy security")
    p.header("Hierarchy security: manager vs. position", "Lets people higher in a hierarchy reach the records of people below them, on top of their roles")

    def tree(x0, title, sub, nodes, edges, perspective, legend):
        p.box(x0, 1.55, 7.9, 8.3, None, fill=WHITE, shadow=True, r=0.14, name=title)
        p.icon("FaUserTie" if "Manager" in title else "FaProjectDiagram", x0 + 0.22, 1.72, 0.62, SLATE)
        p.text(x0 + 1.0, 1.7, 6.7, 0.4, [(title, 15, True, NAVY)], valign="middle")
        p.text(x0 + 1.0, 2.08, 6.7, 0.35, [(sub, 10.5, False, GRAY, True)], valign="middle")
        for a, b, kind in edges:
            ax, ay = nodes[a][1] + 0.95, nodes[a][2] + 0.6
            bx, by = nodes[b][1] + 0.95, nodes[b][2]
            col = {"rw": TEAL, "ro": SLATE, "none": GRAY}[kind]
            mid = (ay + by) / 2
            p.line([(x0 + ax, ay), (x0 + ax, mid), (x0 + bx, mid), (x0 + bx, by)], color=col, lw=2 if kind == "rw" else 1.5, dash=kind == "ro", arrow=kind != "none")
        for key, (lab, nx, ny, style) in nodes.items():
            fill, tc, line = {"me": (NAVY, WHITE, None), "rw": (TEAL, WHITE, None), "ro": (TEAL_T, NAVY, TEAL), "none": (CANVAS, GRAY, GRAY)}[style]
            p.box(x0 + nx, ny, 1.9, 0.6, [(lab, 10.5, True, tc)], fill=fill, line=line, lw=1, dash=style == "ro", r=0.1, shadow=style == "me")
        for k, (lab, col, ds) in enumerate(legend):
            p.line([(x0 + 0.35 + k * 2.5, 6.3), (x0 + 0.85 + k * 2.5, 6.3)], color=col, lw=2, dash=ds, arrow=False)
            p.text(x0 + 0.95 + k * 2.5, 6.13, 1.6, 0.35, [(lab, 10, True, col)], valign="middle")
    mgr_nodes = {"ceo": ("CEO (you)", 3.0, 2.6, "me"), "vps": ("VP Sales", 1.0, 3.75, "rw"), "vpv": ("VP Service", 5.0, 3.75, "rw"),
                 "sm": ("Sales Manager", 1.0, 4.6, "ro"), "vm": ("Service Manager", 5.0, 4.6, "ro"), "s": ("Sales rep", 1.0, 5.45, "ro"),
                 "v": ("Support rep", 5.0, 5.45, "ro")}
    mgr_edges = [("ceo", "vps", "rw"), ("ceo", "vpv", "rw"), ("vps", "sm", "ro"), ("vpv", "vm", "ro"), ("sm", "s", "ro"), ("vm", "v", "ro")]
    tree(0.5, "Manager hierarchy", "Uses the Manager field on each user", mgr_nodes, mgr_edges, "ceo",
         [("read & write (direct)", TEAL, False), ("read-only (deeper)", SLATE, True), ("", WHITE, False)])
    pos_nodes = {"ceo": ("CEO position", 3.0, 2.6, "ro"), "vps": ("VP Sales pos.", 1.0, 3.75, "ro"), "vpv": ("VP Service pos.", 5.0, 3.75, "none"),
                 "sm": ("Sales Mgr (you)", 1.0, 4.6, "me"), "vm": ("Service Mgr pos.", 5.0, 4.6, "none"), "s": ("Sales pos. · Ana, Ben", 1.0, 5.45, "rw"),
                 "v": ("Support pos.", 5.0, 5.45, "none")}
    pos_edges = [("ceo", "vps", "none"), ("ceo", "vpv", "none"), ("vps", "sm", "none"), ("vpv", "vm", "none"), ("sm", "s", "rw"), ("vm", "v", "none")]
    tree(8.6, "Position hierarchy", "Admin-defined positions; users are tagged to one position", pos_nodes, pos_edges, "sm",
         [("read & write (direct)", TEAL, False), ("no access: other path", GRAY, False), ("", WHITE, False)])
    mfacts = ["Direct reports: Read, Write, Append, Append To. Deeper levels: read-only.",
              "Depth limits how many levels of read-only access a manager gets.",
              "Manager must be in the same or parent BU as the report. With modernized BUs, ManagersMustBeInSameOrParentBusinessUnitAsReports = false lifts this.",
              "The manager still needs at least User-level Read on the table."]
    pfacts = ["Higher positions reach only lower positions in their direct ancestor path.",
              "Works across business units, unlike the manager model.",
              "Same rights: direct parent read/write, higher levels read-only within Depth.",
              "Pick one model per environment. Exclude tables that don't need it."]
    for x0, facts in [(0.5, mfacts), (8.6, pfacts)]:
        for k, t in enumerate(facts):
            y = 6.75 + k * 0.76
            p.box(x0 + 0.35, y + 0.08, 0.2, 0.2, None, fill=SLATE, kind="ellipse")
            p.text(x0 + 0.68, y, 7.0, 0.78, [(t, 11.5, False, INK)])
    p.takeaway("Hierarchy security adds manager access on top of roles. Keep 50 or fewer effective users under a manager or position, using Depth.")
    return p


def p_columns(d):
    p = Page(d, 10, "10 Column security & masking")
    p.header("Column security and masking", "Column security profiles decide who can read, unmask, create or update a secured column")
    p.box(0.5, 2.15, 3.4, 2.9, None, fill=NAVY, shadow=True, r=0.14, name="Secured column")
    p.icon("FaLock", 0.7, 2.35, 0.65, AMBER)
    p.text(0.7, 3.1, 3.05, 1.8, [("Contact › Mobile phone", 14, True, WHITE), ("\n\nColumn security: On\nMasking rule: phone number", 11, False, "#DDE6EE")])

    def profile(y, name, who, perms):
        p.box(4.6, y, 5.0, 2.55, None, fill=WHITE, shadow=True, r=0.14, name=name)
        p.text(4.8, y + 0.12, 4.6, 0.4, [(name, 13, True, NAVY)], valign="middle")
        p.text(4.8, y + 0.48, 4.6, 0.3, [(who, 10, False, GRAY, True)], valign="middle")
        for i, (k, v, ok) in enumerate(perms):
            yy = y + 0.9 + i * 0.4
            p.text(4.85, yy, 2.2, 0.36, [(k, 11, False, INK)], valign="middle")
            p.chip(v, 7.4, yy + 0.02, 2.0, 0.32, fill=GREEN if ok else WHITE, tc=WHITE if ok else CORAL, size=10, line=None if ok else CORAL)
    profile(1.55, "Sales Manager profile", "assigned to team: Sales Managers",
            [("Read", "Allowed", True), ("Read unmasked", "Not allowed", False), ("Create", "Not allowed", False), ("Update", "Not allowed", False)])
    profile(4.45, "Vice President profile", "assigned to user: Carla",
            [("Read", "Allowed", True), ("Read unmasked", "One record", True), ("Create", "Allowed", True), ("Update", "Allowed", True)])
    p.line([(3.9, 3.3), (4.6, 2.8)], color=AMBER, lw=2)
    p.line([(3.9, 3.9), (4.6, 5.7)], color=AMBER, lw=2)
    p.text(10.4, 1.5, 6, 0.4, [("What each person sees", 14, True, NAVY)], valign="middle")
    sees = [("Salesperson (no profile)", "********", "Value hidden: not in any profile.", CORAL_T, CORAL, "FaLock", None),
            ("Sales manager", "***-***-4821", "Masked value in grids, forms and exports.", AMBER_T, AMBER, "FaMask", 2.8),
            ("Vice president (Carla)", "+1 425 555 4821", "Masked by default. The eye icon on the form reveals one record, and the request is audited.", GREEN_T, GREEN, "FaEye", 5.7)]
    for i, (who, val, dsc, f, ln, ic, src) in enumerate(sees):
        y = 2.0 + i * 1.7
        p.box(10.4, y, 6.1, 1.5, None, fill=f, line=ln, r=0.12, name=who)
        p.icon(ic, 10.55, y + 0.2, 0.55, ln)
        p.text(11.25, y + 0.12, 2.9, 0.4, [(who, 12, True, NAVY)], valign="middle")
        p.text(13.8, y + 0.12, 2.55, 0.4, [(val, 13, True, INK)], align="right", valign="middle")
        p.text(11.25, y + 0.58, 5.1, 0.85, [(dsc, 10.5, False, INK)])
        if src:
            p.line([(9.6, src), (10.4, y + 0.75)], color=GRAY, lw=1.5)
    p.text(0.5, 7.45, 10, 0.4, [("Set it up in five steps", 14, True, NAVY)], valign="middle")
    steps = [("Enable column security", "on the column in Power Apps"), ("Add a masking rule", "optional; managed environment"),
             ("Create a profile", "PPAC › Column security profiles"), ("Set permissions", "Read, Read unmasked, Create, Update"),
             ("Add users or teams", "teams scale better")]
    cols = [TEAL, AMBER, SLATE, GREEN, NAVY]
    for k, (h, b) in enumerate(steps):
        x = 0.5 + k * 3.22
        p.box(x, 7.95, 3.3, 1.75, None, fill=cols[k], kind="chevron", name=h)
        p.text(x + 0.45, 8.05, 2.5, 0.35, [(f"{k+1}", 16, True, WHITE if cols[k] != AMBER else INK)])
        p.text(x + 0.45, 8.45, 2.45, 1.2, [(h, 12, True, WHITE if cols[k] != AMBER else INK), ("\n" + b, 10, False, WHITE if cols[k] != AMBER else INK)])
    p.takeaway("Column security only narrows what record access allows. System administrators always see secured columns, so test with real personas.")
    return p


def p_map(d):
    p = Page(d, 11, "11 Security model map")
    p.header("How the pieces connect", "Users and teams get roles, roles are anchored to a BU, and records point at an owner and an owning BU")
    p.node(7.0, 1.6, 3.0, 1.1, "Business Unit", "security boundary (tree)", fill=NAVY, icon="FaSitemap", icon_fill=TEAL)
    p.node(2.5, 4.6, 3.0, 1.1, "User", "Entra ID user", fill=AMBER, tc=INK, icon="FaUser", icon_fill=NAVY)
    p.node(7.0, 4.6, 3.0, 1.1, "Security Role", "privileges × depth", fill=SLATE, icon="FaUserShield", icon_fill=NAVY)
    p.node(11.5, 4.6, 3.0, 1.1, "Team", "owner · access · Entra group", fill=GREEN, icon="FaUsers", icon_fill=NAVY)
    p.box(6.5, 7.8, 4.0, 1.9, None, fill=TEAL, shadow=True, r=0.12, name="Record")
    p.icon("FaFileAlt", 6.68, 7.98, 0.6, NAVY)
    p.text(7.4, 7.9, 3.0, 1.7, [("Record", 14, True, WHITE), ("\nuser/team-owned table", 10, False, WHITE),
                                 ("\n\nOwner · Owning BU\nSecured column(s)", 11, True, WHITE)], valign="middle")
    p.node(1.3, 8.2, 3.0, 1.1, "Share", "PrincipalObjectAccess", fill=WHITE, tc=NAVY, line=AMBER, lw=1.5, icon="FaShareAlt", icon_fill=AMBER)
    p.node(12.7, 8.2, 3.3, 1.1, "Column profile", "Read · Unmasked · Create · Update", fill=WHITE, tc=NAVY, line=CORAL, lw=1.5, icon="FaLock", icon_fill=CORAL)

    def lbl(x, y, t, w=2.6, col=GRAY):
        p.text(x, y, w, 0.5, [(t, 10.5, True, col)])
    p.line([(4.0, 4.6), (7.0, 2.45)]); lbl(3.4, 3.2, "belongs to one BU")
    p.line([(13.0, 4.6), (10.0, 2.45)]); lbl(11.9, 3.2, "belongs to one BU")
    p.line([(8.5, 4.6), (8.5, 2.7)], color=SLATE, lw=2); lbl(8.65, 3.35, "assigned from a BU\n(anchors the depth)", w=2.4, col=SLATE)
    p.line([(5.5, 5.15), (7.0, 5.15)], color=SLATE, lw=2); lbl(5.55, 4.7, "has roles", w=1.4, col=SLATE)
    p.line([(11.5, 5.15), (10.0, 5.15)], color=SLATE, lw=2); lbl(10.1, 4.7, "has roles", w=1.4, col=SLATE)
    p.line([(3.4, 5.7), (3.4, 6.6), (13.6, 6.6), (13.6, 5.7)], color=GREEN, lw=1.5); lbl(10.6, 6.62, "member of (inherits team roles)", w=3.0, col=GREEN)
    p.line([(7.4, 7.8), (4.6, 5.7)], color=AMBER, lw=2); lbl(4.3, 6.9, "Owner (user)", w=1.6, col=AMBER_D)
    p.line([(9.6, 7.8), (12.4, 5.7)], color=AMBER, lw=2); lbl(11.4, 6.9, "Owner (team)", w=1.6, col=AMBER_D)
    p.line([(6.5, 8.0), (0.8, 8.0), (0.8, 2.15), (7.0, 2.15)], color=TEAL, lw=2); lbl(0.9, 1.75, "Owning Business Unit", w=2.6, col=TEAL)
    p.line([(4.3, 8.75), (6.5, 8.75)], color=AMBER, lw=1.5, dash=True); lbl(4.4, 8.8, "grants access to", w=2.0, col=AMBER_D)
    p.line([(2.8, 8.2), (3.4, 6.65)], color=AMBER, lw=1.5, dash=True, arrow=False); lbl(1.4, 7.25, "to a user or team", w=1.9, col=AMBER_D)
    p.line([(12.7, 8.75), (10.5, 8.75)], color=CORAL, lw=1.5); lbl(10.6, 8.8, "guards secured columns", w=2.1, col=CORAL)
    p.line([(14.6, 8.2), (14.2, 5.7)], color=CORAL, lw=1.5); lbl(14.5, 7.0, "assigned to users / teams", w=2.3, col=CORAL)
    p.takeaway("Two arrows decide record access: who the record's Owner is, and which BU it belongs to. Everything else adds to that.")
    return p


def p_flow(d):
    p = Page(d, 12, "12 Record access decision flow")
    p.header("Record access decision flow", "How Dataverse decides whether Ana can read an account record, and what she then sees in secured columns")
    cx = 5.5
    p.box(cx - 1.7, 1.5, 3.4, 0.65, [("Ana opens an Account", 13, True, WHITE)], fill=NAVY, kind="pill", shadow=True)
    qs = ["1 · Does any role (hers or a team's) grant Read on Account?", "2 · Is the record inside that role's scope? (see right)",
          "3 · Is it shared with Ana or one of her teams?", "4 · Does hierarchy security make Ana a manager of the owner?"]
    ys = [3.0, 4.75, 6.5, 8.25]
    for q, y in zip(qs, ys):
        p.box(cx - 2.15, y - 0.72, 4.3, 1.44, [(q, 10.5, True, NAVY)], fill=WHITE, line=SLATE, lw=1.75, kind="diamond", margin=0.62, shadow=True)
    lab = lambda x, y, t, c: p.text(x, y, 0.6, 0.3, [(t, 10.5, True, c)])
    p.line([(cx, 2.15), (cx, 2.28)], color=GRAY)
    p.line([(cx, 3.72), (cx, 4.03)], color=GREEN, lw=2); lab(cx + 0.1, 3.72, "Yes", GREEN)
    p.line([(cx, 5.47), (cx, 5.78)], color=CORAL, lw=2); lab(cx + 0.1, 5.47, "No", CORAL)
    p.line([(cx, 7.22), (cx, 7.53)], color=CORAL, lw=2); lab(cx + 0.1, 7.22, "No", CORAL)
    p.line([(cx, 8.97), (cx, 9.25)], color=CORAL, lw=2); lab(cx + 0.1, 8.95, "No", CORAL)
    p.box(cx - 1.4, 9.25, 2.8, 0.6, None, fill=CORAL, r=0.1, shadow=True)
    p.icon("FaTimes", cx - 1.3, 9.32, 0.46, "#A3313D")
    p.text(cx - 0.75, 9.25, 2.1, 0.6, [("Access denied", 12, True, WHITE)], valign="middle")
    p.line([(cx - 2.15, 3.0), (3.0, 3.0)], color=CORAL, lw=2); lab(3.1, 2.62, "No", CORAL)
    p.box(0.5, 2.7, 2.5, 0.6, None, fill=CORAL, r=0.1, shadow=True)
    p.icon("FaTimes", 0.6, 2.77, 0.46, "#A3313D")
    p.text(1.15, 2.7, 1.8, 0.6, [("Access denied", 12, True, WHITE)], valign="middle")
    p.text(0.5, 3.45, 2.6, 1.2, [("Sharing and hierarchy can't give a privilege that no role holds.", 10.5, False, GRAY, True)])
    p.line([(cx + 2.15, 4.75), (9.2, 4.75), (9.2, 6.5), (9.5, 6.5)], color=GREEN, lw=2)
    p.line([(cx + 2.15, 6.5), (9.5, 6.5)], color=GREEN, lw=2)
    p.line([(cx + 2.15, 8.25), (9.2, 8.25), (9.2, 6.5)], color=GREEN, lw=2, arrow=False)
    for y in ys[1:]:
        lab(cx + 2.25, y - 0.35, "Yes", GREEN)
    p.box(9.5, 6.05, 2.6, 0.9, None, fill=GREEN, r=0.12, shadow=True)
    p.icon("FaCheck", 9.62, 6.25, 0.5, "#2E6B43")
    p.text(10.2, 6.05, 1.85, 0.9, [("Access granted", 13, True, WHITE)], valign="middle")
    p.line([(12.1, 6.5), (12.6, 6.5)], color=GRAY, lw=1.75)
    p.box(12.6, 6.0, 3.9, 1.0, None, fill=NAVY, r=0.12, shadow=True)
    p.icon("FaLock", 12.72, 6.2, 0.6, AMBER)
    p.text(13.45, 6.0, 3.0, 1.0, [("Column security check", 12.5, True, WHITE), ("\nfor each secured column", 10, False, "#DDE6EE")], valign="middle")
    p.line([(14.55, 7.0), (14.55, 7.35)], color=GRAY, lw=1.5)
    outs = [("No profile: value hidden (locked)", CORAL_T, CORAL), ("Read allowed: masked value if a masking rule applies", AMBER_T, AMBER),
            ("Read unmasked: real value (one record or all, audited)", GREEN_T, GREEN)]
    for i, (t, f, ln) in enumerate(outs):
        p.box(12.6, 7.35 + i * 0.8, 3.9, 0.66, [(t, 10.5, True, INK)], fill=f, line=ln, align="left", r=0.1, margin=0.15)
    p.box(9.5, 1.5, 7.0, 4.15, None, fill=WHITE, shadow=True, r=0.14, name="Scope panel")
    p.text(9.75, 1.62, 6.6, 0.45, [("Step 2: is the record in the role's scope?", 14, True, NAVY)], valign="middle")
    scope = [("User", "The owner is Ana or one of her teams.", AMBER), ("Business Unit", "The Owning BU is the BU the role was assigned from.", SLATE),
             ("Parent: Child", "The Owning BU is that BU or any BU below it.", TEAL), ("Organization", "Always: any Owning BU.", NAVY)]
    for i, (lv, ds, col) in enumerate(scope):
        y = 2.2 + i * 0.78
        p.chip(lv, 9.75, y, 1.95, 0.5, fill=col, tc=INK if col == AMBER else WHITE, size=11)
        p.text(11.9, y, 4.5, 0.5, [(ds, 11, False, INK)], valign="middle")
    p.text(9.75, 5.25, 6.6, 0.35, [("With modernized BUs, the same role can be held from several BUs.", 10.5, True, TEAL)])
    p.takeaway("Troubleshoot top-down: no role, wrong BU on the role, or the record's Owning BU outside the depth explains most \"I can't see it\" tickets.")
    return p


# ======================================================================= package
def flat_icon(icon, bg):
    """White glyph composited onto an opaque square of the circle colour, so no viewer depends on PNG transparency."""
    import io
    from PIL import Image
    glyph = Image.open(os.path.join(ICON_DIR, icon + ".png")).convert("RGBA")
    base = Image.new("RGBA", glyph.size, bg)
    base.alpha_composite(glyph)
    buf = io.BytesIO()
    base.convert("RGB").save(buf, "PNG")
    return buf.getvalue()


def build(out):
    d = Doc()
    pages = [f(d) for f in (p_overview, p_bu, p_role, p_classic_modern, p_teams, p_entra_sync, p_pattern, p_sharing, p_hierarchy, p_columns, p_map, p_flow)]
    ns = 'xmlns="http://schemas.microsoft.com/office/visio/2012/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    REL = "http://schemas.openxmlformats.org/package/2006/relationships"
    ct = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
          '<Override PartName="/visio/document.xml" ContentType="application/vnd.ms-visio.drawing.main+xml"/>'
          '<Override PartName="/visio/pages/pages.xml" ContentType="application/vnd.ms-visio.pages+xml"/>'
          + "".join(f'<Override PartName="/visio/pages/page{i+1}.xml" ContentType="application/vnd.ms-visio.page+xml"/>' for i in range(len(pages)))
          + '<Override PartName="/visio/windows.xml" ContentType="application/vnd.ms-visio.windows+xml"/>'
          '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
          '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
          '</Types>')
    rels = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Relationships xmlns="{REL}">'
            '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/document" Target="visio/document.xml"/>'
            '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
            '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>'
            '</Relationships>')
    core = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>How Dataverse security works</dc:title><dc:subject>Dataverse security model: visual learning guide</dc:subject></cp:coreProperties>')
    app = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
           '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Visio</Application></Properties>')
    style = ('<Cell N="EnableLineProps" V="1"/><Cell N="EnableFillProps" V="1"/><Cell N="EnableTextProps" V="1"/><Cell N="HideForApply" V="0"/>'
             '<Cell N="LineWeight" V="0.01388889"/><Cell N="LineColor" V="0"/><Cell N="LinePattern" V="1"/><Cell N="Rounding" V="0"/>'
             '<Cell N="EndArrowSize" V="2"/><Cell N="BeginArrow" V="0"/><Cell N="EndArrow" V="0"/><Cell N="LineCap" V="0"/>'
             '<Cell N="BeginArrowSize" V="2"/><Cell N="LineColorTrans" V="0"/><Cell N="FillForegnd" V="1"/><Cell N="FillBkgnd" V="0"/>'
             '<Cell N="FillPattern" V="1"/><Cell N="ShdwForegnd" V="0"/><Cell N="ShdwPattern" V="0"/><Cell N="FillForegndTrans" V="0"/>'
             '<Cell N="FillBkgndTrans" V="0"/><Cell N="ShapeShdwType" V="0"/><Cell N="ShapeShdwOffsetX" V="0"/><Cell N="ShapeShdwOffsetY" V="0"/>'
             '<Cell N="LeftMargin" V="0.05"/><Cell N="RightMargin" V="0.05"/><Cell N="TopMargin" V="0.05"/><Cell N="BottomMargin" V="0.05"/>'
             '<Cell N="VerticalAlign" V="1"/><Cell N="TextBkgnd" V="0"/>'
             '<Section N="Character"><Row IX="0"><Cell N="Font" V="Calibri"/><Cell N="Color" V="0"/><Cell N="Style" V="0"/><Cell N="Size" V="0.1666667"/></Row></Section>'
             '<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="1"/></Row></Section>')
    doc = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><VisioDocument {ns} xml:space="preserve">'
           '<DocumentSettings TopPage="0" DefaultTextStyle="0" DefaultLineStyle="0" DefaultFillStyle="0" DefaultGuideStyle="0">'
           '<GlueSettings>9</GlueSettings><SnapSettings>65847</SnapSettings><SnapExtensions>34</SnapExtensions><DynamicGridEnabled>0</DynamicGridEnabled>'
           '<ProtectStyles>0</ProtectStyles><ProtectShapes>0</ProtectShapes><ProtectMasters>0</ProtectMasters><ProtectBkgnds>0</ProtectBkgnds></DocumentSettings>'
           '<Colors><ColorEntry IX="0" RGB="#000000"/><ColorEntry IX="1" RGB="#FFFFFF"/></Colors>'
           '<FaceNames><FaceName NameU="Calibri" UnicodeRanges="-536859905 -1073732485 9 0" CharSets="536871423 0" Panose="2 15 5 2 2 2 4 3 2 4" Flags="325"/></FaceNames>'
           f'<StyleSheets><StyleSheet ID="0" NameU="No Style" Name="No Style">{style}</StyleSheet></StyleSheets></VisioDocument>')
    doc_rels = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Relationships xmlns="{REL}">'
                '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/pages.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.microsoft.com/visio/2010/relationships/windows" Target="windows.xml"/></Relationships>')
    windows = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Windows ClientWidth="1600" ClientHeight="900" {ns} xml:space="preserve">'
               '<Window ID="0" WindowType="Drawing" WindowState="1073741824" ClientWidth="1600" ClientHeight="900" ContainerType="Page" Page="0" '
               'ViewScale="-1" ViewCenterX="8.5" ViewCenterY="5.5"><ShowRulers>1</ShowRulers><ShowGrid>0</ShowGrid><ShowPageBreaks>0</ShowPageBreaks>'
               '<ShowGuides>1</ShowGuides><ShowConnectionPoints>1</ShowConnectionPoints><GlueSettings>9</GlueSettings><SnapSettings>65847</SnapSettings>'
               '<SnapExtensions>34</SnapExtensions><DynamicGridEnabled>0</DynamicGridEnabled><TabSplitterPos>0.5</TabSplitterPos></Window></Windows>')
    bg = '<Cell N="FillForegnd" V="#FFFFFF"/>'
    pages_xml = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Pages {ns} xml:space="preserve">'
                 + "".join(
                     f'<Page ID="{i}" NameU="{escape(pg.name)}" Name="{escape(pg.name)}" ViewScale="-1" ViewCenterX="{pg.w/2}" ViewCenterY="{pg.h/2}">'
                     f'<PageSheet LineStyle="0" FillStyle="0" TextStyle="0"><Cell N="PageWidth" V="{pg.w}"/><Cell N="PageHeight" V="{pg.h}"/>'
                     f'<Cell N="ShdwOffsetX" V="0.04"/><Cell N="ShdwOffsetY" V="-0.05"/><Cell N="PageScale" V="1" U="IN_F"/><Cell N="DrawingScale" V="1" U="IN_F"/>'
                     f'<Cell N="DrawingSizeType" V="0"/><Cell N="DrawingScaleType" V="0"/><Cell N="InhibitSnap" V="0"/><Cell N="PrintPageOrientation" V="2"/>{bg}'
                     f'</PageSheet><Rel r:id="rId{i+1}"/></Page>' for i, pg in enumerate(pages))
                 + '</Pages>')
    pages_rels = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Relationships xmlns="{REL}">'
                  + "".join(f'<Relationship Id="rId{i+1}" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page{i+1}.xml"/>' for i in range(len(pages)))
                  + '</Relationships>')
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in [("[Content_Types].xml", ct), ("_rels/.rels", rels), ("docProps/core.xml", core), ("docProps/app.xml", app),
                           ("visio/document.xml", doc), ("visio/_rels/document.xml.rels", doc_rels), ("visio/windows.xml", windows),
                           ("visio/pages/pages.xml", pages_xml), ("visio/pages/_rels/pages.xml.rels", pages_rels)]:
            z.writestr(name, data)
        for i, pg in enumerate(pages):
            z.writestr(f"visio/pages/page{i+1}.xml", pg.xml())
            if pg.rels:
                prel = "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="../media/{t}"/>'
                               for t, rid in pg.rels.items())
                z.writestr(f"visio/pages/_rels/page{i+1}.xml.rels",
                           f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Relationships xmlns="{REL}">{prel}</Relationships>')
        for (icon, bg), fname in d.images.items():
            z.writestr(f"visio/media/{fname}", flat_icon(icon, bg))
    print("wrote", out, f"({len(pages)} pages, {len(d.images)} icons)")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "Dataverse-Security-Diagrams.vsdx")
