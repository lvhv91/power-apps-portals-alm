"""Builds Dataverse-Security-Diagrams.vsdx (no dependencies beyond the standard library).

Usage: python3 build_visio.py <output.vsdx>

Every diagram is drawn with native Visio shapes (rectangles, rounded rectangles,
ellipses, diamonds, polylines with arrowheads and text), so it can be edited in Visio.
Coordinates are written top-left based in inches and converted to Visio's
bottom-left page coordinates.
"""
import sys
import zipfile
from xml.sax.saxutils import escape

NAVY, TEAL, AMBER, CORAL, SLATE, GREEN, GRAY = "#17324D", "#0E7C7B", "#F2A93B", "#C8414F", "#5C7FA3", "#3F8F5A", "#6B7686"
LIGHT, WHITE, INK = "#EEF3F6", "#FFFFFF", "#1A2230"
TEAL_T, AMBER_T, CORAL_T, SLATE_T, GREEN_T = "#DCEFEE", "#FDF0DA", "#F6DDE0", "#E2E9F1", "#DDEEE2"
PT = 1 / 72.0


class Page:
    def __init__(self, name, w=17.0, h=11.0):
        self.name, self.w, self.h = name, w, h
        self.shapes = []
        self.next_id = 1

    def _id(self):
        i = self.next_id
        self.next_id += 1
        return i

    # ---------- primitives ----------
    def box(self, x, y, w, h, runs=None, fill=WHITE, line=None, lw=1.0, dash=False, kind="rect",
            round_=0.08, align="center", valign="middle", margin=0.08, name=None):
        """runs: str or list of (text, size_pt, bold, color) tuples; '\n' inside text breaks lines."""
        if isinstance(runs, str):
            runs = [(runs, 12, False, INK)]
        runs = runs or []
        sid = self._id()
        X, Y = x + w / 2, self.h - (y + h / 2)
        c = [
            f'<Cell N="PinX" V="{X:.4f}"/>', f'<Cell N="PinY" V="{Y:.4f}"/>',
            f'<Cell N="Width" V="{w:.4f}"/>', f'<Cell N="Height" V="{h:.4f}"/>',
            f'<Cell N="LocPinX" V="{w/2:.4f}" F="Width*0.5"/>', f'<Cell N="LocPinY" V="{h/2:.4f}" F="Height*0.5"/>',
            '<Cell N="Angle" V="0"/>',
            f'<Cell N="FillForegnd" V="{fill or WHITE}"/>', f'<Cell N="FillPattern" V="{1 if fill else 0}"/>',
            f'<Cell N="LineColor" V="{line or WHITE}"/>', f'<Cell N="LinePattern" V="{(2 if dash else 1) if line else 0}"/>',
            f'<Cell N="LineWeight" V="{lw*PT:.5f}"/>',
            f'<Cell N="Rounding" V="{round_ if kind == "rect" else 0}"/>',
            f'<Cell N="VerticalAlign" V="{ {"top": 0, "middle": 1, "bottom": 2}[valign] }"/>',
            f'<Cell N="LeftMargin" V="{margin}"/>', f'<Cell N="RightMargin" V="{margin}"/>',
            f'<Cell N="TopMargin" V="{margin*0.6}"/>', f'<Cell N="BottomMargin" V="{margin*0.6}"/>',
        ]
        chars = "".join(
            f'<Row IX="{i}"><Cell N="Font" V="Calibri"/><Cell N="Color" V="{col}"/>'
            f'<Cell N="Size" V="{sz*PT:.5f}" U="PT"/><Cell N="Style" V="{1 if b else 0}"/></Row>'
            for i, (_, sz, b, col) in enumerate(runs))
        para = f'<Row IX="0"><Cell N="HorzAlign" V="{ {"left": 0, "center": 1, "right": 2}[align] }"/><Cell N="SpAfter" V="0"/></Row>'
        if kind == "ellipse":
            geom = (f'<Section N="Geometry" IX="0"><Cell N="NoFill" V="0"/><Cell N="NoLine" V="0"/>'
                    f'<Row T="Ellipse" IX="1"><Cell N="X" V="{w/2:.4f}"/><Cell N="Y" V="{h/2:.4f}"/>'
                    f'<Cell N="A" V="{w:.4f}"/><Cell N="B" V="{h/2:.4f}"/><Cell N="C" V="{w/2:.4f}"/><Cell N="D" V="{h:.4f}"/></Row></Section>')
        else:
            pts = [(0.5, 0), (1, 0.5), (0.5, 1), (0, 0.5), (0.5, 0)] if kind == "diamond" else [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)]
            rows = "".join(
                f'<Row T="{"RelMoveTo" if i == 0 else "RelLineTo"}" IX="{i+1}"><Cell N="X" V="{px}"/><Cell N="Y" V="{py}"/></Row>'
                for i, (px, py) in enumerate(pts))
            geom = f'<Section N="Geometry" IX="0"><Cell N="NoFill" V="0"/><Cell N="NoLine" V="0"/>{rows}</Section>'
        text = "".join(f'<cp IX="{i}"/>{escape(t)}' for i, (t, *_ ) in enumerate(runs))
        nm = f' NameU="{escape(name)}" Name="{escape(name)}"' if name else ""
        self.shapes.append(
            f'<Shape ID="{sid}"{nm} Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0">{"".join(c)}'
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
        rows = "".join(
            f'<Row T="{"MoveTo" if i == 0 else "LineTo"}" IX="{i+1}"><Cell N="X" V="{px-minx:.4f}"/><Cell N="Y" V="{py-miny:.4f}"/></Row>'
            for i, (px, py) in enumerate(P))
        self.shapes.append(
            f'<Shape ID="{sid}" NameU="Connector line" Name="Connector line" Type="Shape" LineStyle="0" FillStyle="0" TextStyle="0">'
            f'<Cell N="PinX" V="{minx+w/2:.4f}"/><Cell N="PinY" V="{miny+h/2:.4f}"/>'
            f'<Cell N="Width" V="{w:.4f}"/><Cell N="Height" V="{h:.4f}"/>'
            f'<Cell N="LocPinX" V="{w/2:.4f}"/><Cell N="LocPinY" V="{h/2:.4f}"/><Cell N="Angle" V="0"/>'
            f'<Cell N="LineColor" V="{color}"/><Cell N="LinePattern" V="{2 if dash else 1}"/>'
            f'<Cell N="LineWeight" V="{lw*PT:.5f}"/><Cell N="FillPattern" V="0"/>'
            f'<Cell N="EndArrow" V="{13 if arrow else 0}"/><Cell N="BeginArrow" V="{13 if begin_arrow else 0}"/>'
            f'<Cell N="EndArrowSize" V="2"/><Cell N="BeginArrowSize" V="2"/>'
            f'<Section N="Geometry" IX="0"><Cell N="NoFill" V="1"/><Cell N="NoLine" V="0"/>{rows}</Section></Shape>')
        return sid

    # ---------- composites ----------
    def title(self, t, sub):
        self.text(0.5, 0.3, 16, 0.6, [(t, 26, True, NAVY)])
        self.text(0.5, 0.88, 16, 0.4, [(sub, 14, False, TEAL)])
        self.text(0.5, self.h - 0.4, 10, 0.3, [("Dataverse security · visual guide", 9, False, GRAY)])

    def node(self, x, y, w, h, head, sub=None, fill=TEAL, tc=WHITE, **kw):
        runs = [(head, 14, True, tc)] + ([("\n" + sub, 11, False, tc)] if sub else [])
        return self.box(x, y, w, h, runs, fill=fill, **kw)

    def xml(self):
        return ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
                '<PageContents xmlns="http://schemas.microsoft.com/office/visio/2012/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xml:space="preserve">'
                f'<Shapes>{"".join(self.shapes)}</Shapes></PageContents>')


# =====================================================================
def page_bu_tree():
    p = Page("1 BU hierarchy & access levels")
    p.title("Business unit hierarchy and access levels",
            "How far one privilege reaches, for Ana's Salesperson role assigned from the Sales business unit")
    # Organization container
    p.box(0.5, 1.45, 10.7, 9.0, None, fill="#F6F8FA", line=NAVY, lw=1.5, round_=0.15, name="Organization scope")
    p.text(0.7, 1.55, 4.5, 0.35, [("ORGANIZATION (Global): every BU", 12, True, NAVY)])
    # Parent: Child container around Sales subtree
    p.box(0.75, 3.4, 4.65, 3.75, None, fill=TEAL_T, line=TEAL, lw=1.5, dash=True, round_=0.12, name="Parent-Child scope")
    p.text(0.9, 6.75, 4.4, 0.35, [("PARENT: CHILD (Deep): Sales + its child BUs", 11, True, TEAL)])
    L = dict(color=GRAY, lw=1.25, arrow=False)
    p.node(4.5, 1.95, 2.6, 0.9, "Contoso", "Root business unit", fill=NAVY)
    p.node(0.95, 3.75, 2.4, 0.95, "Sales", "Business unit", fill=TEAL, line=AMBER, lw=4)
    p.node(5.75, 3.75, 2.4, 0.95, "Service", "Business unit")
    p.node(8.45, 3.75, 2.4, 0.95, "Finance", "Business unit")
    p.node(0.95, 5.55, 2.0, 0.9, "Sales EMEA", "Child BU", fill=WHITE, tc=NAVY, line=TEAL)
    p.node(3.15, 5.55, 2.0, 0.9, "Sales Americas", "Child BU", fill=WHITE, tc=NAVY, line=TEAL)
    p.node(5.75, 5.55, 2.4, 0.9, "Service Tier 2", "Child BU", fill=WHITE, tc=NAVY, line=GRAY)
    p.line([(5.8, 2.85), (5.8, 3.3), (2.15, 3.3), (2.15, 3.75)], **L)
    p.line([(5.8, 3.3), (9.65, 3.3), (9.65, 3.75)], **L)
    p.line([(5.8, 3.3), (6.95, 3.3), (6.95, 3.75)], **L)
    p.line([(2.15, 4.7), (2.15, 5.1), (1.95, 5.1), (1.95, 5.55)], **L)
    p.line([(2.15, 5.1), (4.15, 5.1), (4.15, 5.55)], **L)
    p.line([(6.95, 4.7), (6.95, 5.55)], **L)
    p.text(3.45, 3.85, 1.9, 0.75, [("BUSINESS UNIT (Local): Sales only", 11, True, "#B7791F")])
    # Ana
    p.box(0.95, 7.6, 4.4, 0.95, [("Ana Silva", 13, True, INK), ("\nUser in Sales · role Salesperson assigned from Sales", 11, False, INK)],
          fill=AMBER_T, line=AMBER, lw=1.5, name="User Ana")
    p.line([(0.95, 8.05), (0.62, 8.05), (0.62, 4.2), (0.95, 4.2)], color=AMBER, lw=2, dash=True)
    p.box(5.75, 7.6, 5.1, 0.95, [("USER (Basic): ", 11, True, "#B7791F"),
                                  ("only records Ana or her teams own, or that are shared with her, in any BU", 11, False, INK)],
          fill=WHITE, line=AMBER, align="left", name="User scope")
    p.text(0.95, 8.85, 10, 0.9, [("Modernized BUs: Ana could live in the root BU. Scope is still measured from Sales, the BU the role was assigned from. "
                                  "Roles from Service or Finance would add those scopes alongside it.", 12, False, INK)])
    # Legend
    p.box(11.6, 1.45, 4.9, 9.0, None, fill=LIGHT, line=None, round_=0.12, name="Legend panel")
    p.text(11.85, 1.6, 4.5, 0.4, [("Access levels (privilege depth)", 15, True, NAVY)])
    rows = [
        ("None", "No access to the table, not even own records.", WHITE, GRAY, False),
        ("User · Basic", "Records owned by the user or their teams, or shared with them.", AMBER_T, AMBER, False),
        ("Business Unit · Local", "All records whose Owning BU is the role's BU.", TEAL, AMBER, False),
        ("Parent: Child · Deep", "The role's BU plus every BU below it.", TEAL_T, TEAL, True),
        ("Organization · Global", "All records in the environment.", "#F6F8FA", NAVY, False),
    ]
    for i, (h, d, f, ln, ds) in enumerate(rows):
        y = 2.25 + i * 1.45
        p.box(11.85, y, 0.7, 0.7, None, fill=f, line=ln, lw=3 if i == 2 else 1.5, dash=ds, name="swatch")
        p.text(12.75, y - 0.05, 3.6, 0.35, [(h, 13, True, NAVY)])
        p.text(12.75, y + 0.3, 3.6, 0.85, [(d, 11, False, INK)])
    p.text(11.85, 9.5, 4.5, 0.8, [("Roles combine: the deepest level across all of a user's roles wins.", 11, True, TEAL)])
    return p


def page_classic_vs_modern():
    p = Page("2 Classic vs modernized BUs")
    p.title("Classic (hierarchical) vs. modernized (matrix) business units",
            "Turn on Record ownership across business units to go from the left model to the right one")
    for i, modern in enumerate([False, True]):
        x0 = 0.5 + i * 8.25
        p.box(x0, 1.45, 7.85, 9.0, None, fill="#F6F8FA", line=None, round_=0.12, name="panel")
        p.box(x0 + 0.25, 1.65, 3.3, 0.5, [("Modernized · matrix" if modern else "Classic · hierarchical", 13, True, WHITE)],
              fill=TEAL if modern else GRAY, round_=0.25)
        root_runs = [("Root BU", 14, True, WHITE)] + ([("\nAna lives here", 11, False, WHITE)] if modern else [])
        p.box(x0 + 2.6, 2.5, 2.65, 0.9, root_runs, fill=NAVY)
        for j, (bu, ok) in enumerate([("Sales BU", True), ("Service BU", modern)]):
            bx = x0 + 0.3 + j * 3.85
            p.box(bx, 4.2, 3.4, 2.8, None, fill=TEAL_T if ok else WHITE, line=TEAL if ok else GRAY, lw=1.25, name=bu)
            p.text(bx + 0.15, 4.28, 3.0, 0.35, [(bu, 13, True, NAVY)])
            for k in range(2):
                p.box(bx + 0.2 + k * 1.55, 6.2, 1.45, 0.55,
                      [(f"Account {k+1}" if ok else "No access", 11, True, WHITE if ok else GRAY)],
                      fill=TEAL if ok else WHITE, line=None if ok else GRAY, lw=0.75)
            if not modern:
                who = "Ana · role from Sales" if j == 0 else "Ben · role from Service"
                p.box(bx + 0.2, 4.75, 3.0, 0.5, [(who, 11, True, INK)], fill=AMBER, round_=0.25)
            else:
                p.box(bx + 0.2, 4.75, 3.0, 0.5, [(f"Ana's role from {bu.split()[0]}", 11, True, INK)], fill=AMBER, round_=0.25)
            p.box(bx + 0.2, 5.4, 3.0, 0.55, [("Default team: all BU users", 10, False, GRAY)], fill=WHITE, line=GRAY, lw=0.5, dash=True)
        if modern:
            p.line([(x0 + 3.2, 3.4), (x0 + 2.0, 4.2)], color=AMBER, lw=2.5)
            p.line([(x0 + 4.65, 3.4), (x0 + 5.85, 4.2)], color=AMBER, lw=2.5)
            p.text(x0 + 0.4, 3.45, 2.3, 0.6, [("role assigned from Sales", 10, True, "#B7791F")], align="right")
            p.text(x0 + 5.2, 3.45, 2.4, 0.6, [("role assigned from Service", 10, True, "#B7791F")])
            p.box(x0 + 0.3, 7.25, 7.25, 0.75, [("New account → Owning Business Unit picked on create (Sales or Service). "
                                                "It stays there when the owner changes, if AlwaysMoveRecordToOwnerBusinessUnit = false.", 11, False, INK)],
                  fill=WHITE, line=TEAL, align="left")
            pts = ["• Users can sit in any BU, often the root", "• Roles from several BUs, each scoping that BU's data",
                   "• Owner and Owning BU can differ", "• Often driven by one Entra group team per BU"]
        else:
            p.line([(x0 + 3.2, 3.4), (x0 + 2.0, 4.2)], color=GRAY, lw=1.25, arrow=False)
            p.line([(x0 + 4.65, 3.4), (x0 + 5.85, 4.2)], color=GRAY, lw=1.25, arrow=False)
            p.box(x0 + 0.3, 7.25, 7.25, 0.75, [("Assign Ana's account to Ben → the record moves to Service with him, "
                                                "and Sales BU-level users lose access to it.", 11, False, INK)],
                  fill=WHITE, line=CORAL, align="left")
            pts = ["• Users get roles only from their own BU", "• Owning BU always equals the owner's BU",
                   "• Cross-BU access needs owner teams or sharing", "• Moving a user to another BU moves their records"]
        p.text(x0 + 0.3, 8.25, 7.3, 2.0, [("\n".join(pts), 13, False, INK)])
    return p


def page_model_map():
    p = Page("3 Security model map")
    p.title("Dataverse security model: how the pieces connect",
            "Users and teams get roles, roles are anchored to a BU, records point at an owner and an owning BU")
    p.node(7.0, 1.6, 3.0, 1.1, "Business Unit", "security boundary (tree)", fill=NAVY)
    p.node(2.5, 4.6, 3.0, 1.1, "User", "Entra ID user", fill=AMBER, tc=INK)
    p.node(7.0, 4.6, 3.0, 1.1, "Security Role", "privileges × depth per table", fill=SLATE)
    p.node(11.5, 4.6, 3.0, 1.1, "Team", "owner · access · Entra group", fill=GREEN)
    p.box(6.5, 7.8, 4.0, 1.9, [("Record", 15, True, WHITE), ("\nuser/team-owned table", 11, False, WHITE),
                               ("\n\nOwner  ·  Owning Business Unit\nSecured column(s)", 12, True, WHITE)], fill=TEAL)
    p.node(1.3, 8.2, 3.0, 1.1, "Share", "PrincipalObjectAccess", fill=WHITE, tc=NAVY, line=AMBER, lw=1.5)
    p.node(12.7, 8.2, 3.2, 1.1, "Column security profile", "Read · Unmasked · Create · Update", fill=WHITE, tc=NAVY, line=CORAL, lw=1.5)

    def lbl(x, y, t, w=2.6, col=GRAY, align="left"):
        p.text(x, y, w, 0.5, [(t, 11, True, col)], align=align)
    p.line([(4.0, 4.6), (7.0, 2.45)]); lbl(3.4, 3.2, "belongs to one BU")
    p.line([(13.0, 4.6), (10.0, 2.45)]); lbl(11.9, 3.2, "belongs to one BU")
    p.line([(8.5, 4.6), (8.5, 2.7)], color=SLATE, lw=2); lbl(8.65, 3.35, "assigned from a BU\n(anchors the depth)", w=2.4, col=SLATE)
    p.line([(5.5, 5.15), (7.0, 5.15)], color=SLATE, lw=2); lbl(5.55, 4.7, "has roles", w=1.4, col=SLATE)
    p.line([(11.5, 5.15), (10.0, 5.15)], color=SLATE, lw=2); lbl(10.1, 4.7, "has roles", w=1.4, col=SLATE)
    p.line([(3.4, 5.7), (3.4, 6.6), (13.6, 6.6), (13.6, 5.7)], color=GREEN, lw=1.5); lbl(10.6, 6.62, "member of (inherits team roles)", w=3.0, col=GREEN)
    p.line([(7.4, 7.8), (4.6, 5.7)], color=AMBER, lw=2); lbl(4.3, 6.9, "Owner (user)", w=1.6, col="#B7791F")
    p.line([(9.6, 7.8), (12.4, 5.7)], color=AMBER, lw=2); lbl(11.4, 6.9, "Owner (team)", w=1.6, col="#B7791F")
    p.line([(6.5, 8.0), (0.8, 8.0), (0.8, 2.15), (7.0, 2.15)], color=TEAL, lw=2); lbl(0.9, 1.75, "Owning Business Unit", w=2.6, col=TEAL)
    p.line([(4.3, 8.75), (6.5, 8.75)], color=AMBER, lw=1.5, dash=True); lbl(4.4, 8.8, "grants access to", w=2.0, col="#B7791F")
    p.line([(2.8, 8.2), (3.4, 6.65)], color=AMBER, lw=1.5, dash=True, arrow=False); lbl(1.4, 7.25, "to a user or team", w=1.9, col="#B7791F")
    p.line([(12.7, 8.75), (10.5, 8.75)], color=CORAL, lw=1.5); lbl(10.6, 8.8, "guards secured columns", w=2.1, col=CORAL)
    p.line([(14.6, 8.2), (14.2, 5.7)], color=CORAL, lw=1.5); lbl(14.5, 7.0, "assigned to users / teams", w=2.3, col=CORAL)
    p.text(0.5, 10.0, 16, 0.4, [("Hierarchy security (manager or position) adds read/write for managers. It is not drawn here, to keep the map readable.", 11, False, GRAY)])
    return p


def page_flow():
    p = Page("4 Record access decision flow")
    p.title("Record access decision flow", "How Dataverse decides whether Ana can read an account record, and what she then sees in secured columns")
    cx = 5.5
    p.box(cx - 1.6, 1.45, 3.2, 0.7, [("Ana opens an Account", 13, True, WHITE)], fill=NAVY, kind="ellipse")
    qs = ["1 · Does any role (hers or a team's) grant Read on Account?",
          "2 · Is the record inside that role's scope? (see right)",
          "3 · Is it shared with Ana or one of her teams?",
          "4 · Does hierarchy security make Ana a manager of the owner?"]
    ys = [3.15, 4.95, 6.75, 8.55]
    for q, y in zip(qs, ys):
        p.box(cx - 2.1, y - 0.75, 4.2, 1.5, [(q, 11, True, NAVY)], fill=WHITE, line=SLATE, lw=1.75, kind="diamond", margin=0.6)
    p.line([(cx, 2.15), (cx, 2.4)], color=GRAY)
    p.line([(cx, 3.9), (cx, 4.2)], color=GREEN, lw=2); p.text(cx + 0.1, 3.88, 0.6, 0.3, [("Yes", 11, True, GREEN)])
    p.line([(cx, 5.7), (cx, 6.0)], color=CORAL, lw=2); p.text(cx + 0.1, 5.68, 0.6, 0.3, [("No", 11, True, CORAL)])
    p.line([(cx, 7.5), (cx, 7.8)], color=CORAL, lw=2); p.text(cx + 0.1, 7.48, 0.6, 0.3, [("No", 11, True, CORAL)])
    p.line([(cx, 9.3), (cx, 9.7)], color=CORAL, lw=2); p.text(cx + 0.1, 9.33, 0.6, 0.3, [("No", 11, True, CORAL)])
    p.box(cx - 1.3, 9.7, 2.6, 0.6, [("✕ Access denied", 13, True, WHITE)], fill=CORAL)
    p.line([(cx - 2.1, 3.15), (2.9, 3.15)], color=CORAL, lw=2); p.text(2.95, 2.8, 0.5, 0.3, [("No", 11, True, CORAL)])
    p.box(0.5, 2.85, 2.4, 0.6, [("✕ Access denied", 13, True, WHITE)], fill=CORAL)
    p.text(0.5, 3.55, 2.6, 1.2, [("Sharing and hierarchy can't give a privilege that no role holds.", 11, False, GRAY)])
    p.line([(cx + 2.1, 4.95), (9.2, 4.95), (9.2, 6.75), (9.5, 6.75)], color=GREEN, lw=2)
    p.line([(cx + 2.1, 6.75), (9.5, 6.75)], color=GREEN, lw=2)
    p.line([(cx + 2.1, 8.55), (9.2, 8.55), (9.2, 6.75)], color=GREEN, lw=2, arrow=False)
    for y in ys[1:]:
        p.text(cx + 2.2, y - 0.35, 0.6, 0.3, [("Yes", 11, True, GREEN)])
    p.box(9.5, 6.3, 2.5, 0.9, [("✓ Access granted", 14, True, WHITE)], fill=GREEN)
    p.line([(12.0, 6.75), (12.6, 6.75)], color=GRAY, lw=1.75)
    p.box(12.6, 6.25, 3.9, 1.0, [("Column security check", 13, True, WHITE), ("\nfor each secured column", 11, False, WHITE)], fill=NAVY)
    p.line([(14.55, 7.25), (14.55, 7.65)], color=GRAY, lw=1.5)
    outs = [("No profile → value hidden (locked)", CORAL_T, CORAL),
            ("Read allowed → masked value if a masking rule applies", AMBER_T, AMBER),
            ("Read unmasked → real value (one record or all, audited)", GREEN_T, GREEN)]
    for i, (t, f, ln) in enumerate(outs):
        p.box(12.6, 7.65 + i * 0.8, 3.9, 0.65, [(t, 11, True, INK)], fill=f, line=ln, align="left")
    p.box(9.5, 1.45, 7.0, 4.2, None, fill=LIGHT, round_=0.12, name="Scope panel")
    p.text(9.75, 1.6, 6.6, 0.4, [("Step 2: is the record in the role's scope?", 15, True, NAVY)])
    scope = [("User", "the owner is Ana or one of her teams", AMBER),
             ("Business Unit", "the Owning BU is the BU the role was assigned from", SLATE),
             ("Parent: Child", "the Owning BU is that BU or any BU below it", TEAL),
             ("Organization", "always: any Owning BU", NAVY)]
    for i, (lv, d, col) in enumerate(scope):
        y = 2.2 + i * 0.8
        p.box(9.75, y, 1.9, 0.55, [(lv, 12, True, WHITE)], fill=col, round_=0.25)
        p.text(11.85, y + 0.1, 4.5, 0.5, [(d, 12, False, INK)])
    p.text(9.75, 5.25, 6.6, 0.35, [("With modernized BUs, a user can hold the same role from several BUs.", 11, True, TEAL)])
    return p


def page_columns():
    p = Page("5 Column security & masking")
    p.title("Column security and masking", "Column security profiles decide who can read, unmask, create or update a secured column")
    p.box(0.6, 2.3, 3.4, 2.6, [("Contact › Mobile phone", 15, True, WHITE), ("\n\nColumn security: On\nMasking rule: phone number", 12, False, WHITE)],
          fill=NAVY, align="left", valign="top", margin=0.2)

    def profile(y, name, who, perms):
        p.box(5.0, y, 4.8, 2.6, None, fill=LIGHT, line=None, name=name)
        p.text(5.2, y + 0.1, 4.4, 0.4, [(name, 14, True, NAVY), ("   " + who, 11, False, GRAY)])
        for i, (k, v, ok) in enumerate(perms):
            yy = y + 0.65 + i * 0.47
            p.text(5.25, yy, 2.1, 0.4, [(k, 12, False, INK)], valign="middle")
            p.box(7.5, yy, 2.1, 0.4, [(v, 11, True, WHITE if ok else CORAL)], fill=GREEN if ok else WHITE,
                  line=None if ok else CORAL, round_=0.2)
    profile(1.6, "Sales Manager profile", "assigned to team: Sales Managers",
            [("Read", "Allowed", True), ("Read unmasked", "Not allowed", False), ("Create", "Not allowed", False), ("Update", "Not allowed", False)])
    profile(4.6, "Vice President profile", "assigned to user: Carla",
            [("Read", "Allowed", True), ("Read unmasked", "One record", True), ("Create", "Allowed", True), ("Update", "Allowed", True)])
    p.line([(4.0, 3.2), (5.0, 2.9)], color=AMBER, lw=2)
    p.line([(4.0, 4.0), (5.0, 5.9)], color=AMBER, lw=2)
    p.text(10.9, 1.25, 5.5, 0.4, [("What each person sees", 15, True, NAVY)])
    sees = [("Salesperson (no profile)", "🔒 ********", "Value hidden. Not in any profile.", CORAL_T, CORAL, None),
            ("Sales manager", "***-***-4821", "Masked value in grids, forms and exports.", AMBER_T, AMBER, 2.9),
            ("Vice president (Carla)", "+1 425 555 4821", "Masked by default. The eye icon on the form reveals one record (audited).", GREEN_T, GREEN, 5.9)]
    for i, (who, val, d, f, ln, src) in enumerate(sees):
        y = 1.75 + i * 1.75
        p.box(10.9, y, 5.6, 1.5, None, fill=f, line=ln, name=who)
        p.text(11.1, y + 0.12, 3.0, 0.4, [(who, 13, True, NAVY)])
        p.text(13.6, y + 0.12, 2.75, 0.4, [(val, 14, True, INK)], align="right")
        p.text(11.1, y + 0.62, 5.2, 0.8, [(d, 11, False, INK)])
        if src:
            p.line([(9.8, src), (10.9, y + 0.75)], color=GRAY, lw=1.5)
    notes = [("Record access first", "Column security only narrows what a role already lets the user open."),
             ("Admins see everything", "System administrators always see secured columns. Test with persona accounts."),
             ("Masking", "Needs a managed environment. Grant 'All records' unmasked only to back-end services."),
             ("Field sharing", "A secured column can also be shared on a single record with a user or team.")]
    for i, (h, d) in enumerate(notes):
        x = 0.6 + i * 4.0
        p.box(x, 7.9, 3.8, 1.2, [(h, 13, True, NAVY), ("\n" + d, 11, False, INK)], fill=LIGHT, align="left", valign="top", margin=0.18)
    return p


# =====================================================================
def build(out):
    pages = [page_bu_tree(), page_classic_vs_modern(), page_model_map(), page_flow(), page_columns()]
    ns = 'xmlns="http://schemas.microsoft.com/office/visio/2012/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"'
    REL = "http://schemas.openxmlformats.org/package/2006/relationships"
    ct = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
          '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
          '<Default Extension="xml" ContentType="application/xml"/>'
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
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title>How Dataverse security works</dc:title><dc:subject>Business units, ownership, roles, teams, column security</dc:subject>'
            '</cp:coreProperties>')
    app = ('<?xml version="1.0" encoding="utf-8" standalone="yes"?>'
           '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"><Application>Microsoft Visio</Application></Properties>')
    style_cells = ('<Cell N="EnableLineProps" V="1"/><Cell N="EnableFillProps" V="1"/><Cell N="EnableTextProps" V="1"/>'
                   '<Cell N="HideForApply" V="0"/><Cell N="LineWeight" V="0.01388889"/><Cell N="LineColor" V="0"/>'
                   '<Cell N="LinePattern" V="1"/><Cell N="Rounding" V="0"/><Cell N="EndArrowSize" V="2"/><Cell N="BeginArrow" V="0"/>'
                   '<Cell N="EndArrow" V="0"/><Cell N="LineCap" V="0"/><Cell N="BeginArrowSize" V="2"/><Cell N="LineColorTrans" V="0"/>'
                   '<Cell N="FillForegnd" V="1"/><Cell N="FillBkgnd" V="0"/><Cell N="FillPattern" V="1"/><Cell N="ShdwForegnd" V="0"/>'
                   '<Cell N="ShdwPattern" V="0"/><Cell N="FillForegndTrans" V="0"/><Cell N="FillBkgndTrans" V="0"/>'
                   '<Cell N="LeftMargin" V="0.05"/><Cell N="RightMargin" V="0.05"/><Cell N="TopMargin" V="0.05"/><Cell N="BottomMargin" V="0.05"/>'
                   '<Cell N="VerticalAlign" V="1"/><Cell N="TextBkgnd" V="0"/>'
                   '<Section N="Character"><Row IX="0"><Cell N="Font" V="Calibri"/><Cell N="Color" V="0"/><Cell N="Style" V="0"/>'
                   '<Cell N="Size" V="0.1666667"/></Row></Section>'
                   '<Section N="Paragraph"><Row IX="0"><Cell N="HorzAlign" V="1"/></Row></Section>')
    doc = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><VisioDocument {ns} xml:space="preserve">'
           '<DocumentSettings TopPage="0" DefaultTextStyle="0" DefaultLineStyle="0" DefaultFillStyle="0" DefaultGuideStyle="0">'
           '<GlueSettings>9</GlueSettings><SnapSettings>65847</SnapSettings><SnapExtensions>34</SnapExtensions>'
           '<DynamicGridEnabled>0</DynamicGridEnabled><ProtectStyles>0</ProtectStyles><ProtectShapes>0</ProtectShapes>'
           '<ProtectMasters>0</ProtectMasters><ProtectBkgnds>0</ProtectBkgnds></DocumentSettings>'
           '<Colors><ColorEntry IX="0" RGB="#000000"/><ColorEntry IX="1" RGB="#FFFFFF"/></Colors>'
           '<FaceNames><FaceName NameU="Calibri" UnicodeRanges="-536859905 -1073732485 9 0" CharSets="536871423 0" Panose="2 15 5 2 2 2 4 3 2 4" Flags="325"/></FaceNames>'
           f'<StyleSheets><StyleSheet ID="0" NameU="No Style" Name="No Style">{style_cells}</StyleSheet></StyleSheets>'
           '</VisioDocument>')
    doc_rels = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Relationships xmlns="{REL}">'
                '<Relationship Id="rId1" Type="http://schemas.microsoft.com/visio/2010/relationships/pages" Target="pages/pages.xml"/>'
                '<Relationship Id="rId2" Type="http://schemas.microsoft.com/visio/2010/relationships/windows" Target="windows.xml"/>'
                '</Relationships>')
    windows = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Windows ClientWidth="1600" ClientHeight="900" {ns} xml:space="preserve">'
               '<Window ID="0" WindowType="Drawing" WindowState="1073741824" ClientWidth="1600" ClientHeight="900" '
               'ContainerType="Page" Page="0" ViewScale="-1" ViewCenterX="8.5" ViewCenterY="5.5">'
               '<ShowRulers>1</ShowRulers><ShowGrid>0</ShowGrid><ShowPageBreaks>0</ShowPageBreaks><ShowGuides>1</ShowGuides>'
               '<ShowConnectionPoints>1</ShowConnectionPoints><GlueSettings>9</GlueSettings><SnapSettings>65847</SnapSettings>'
               '<SnapExtensions>34</SnapExtensions><DynamicGridEnabled>0</DynamicGridEnabled><TabSplitterPos>0.5</TabSplitterPos>'
               '</Window></Windows>')
    pages_xml = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Pages {ns} xml:space="preserve">'
                 + "".join(
                     f'<Page ID="{i}" NameU="{escape(pg.name)}" Name="{escape(pg.name)}" ViewScale="-1" ViewCenterX="{pg.w/2}" ViewCenterY="{pg.h/2}">'
                     f'<PageSheet LineStyle="0" FillStyle="0" TextStyle="0">'
                     f'<Cell N="PageWidth" V="{pg.w}"/><Cell N="PageHeight" V="{pg.h}"/><Cell N="ShdwOffsetX" V="0.125"/>'
                     f'<Cell N="ShdwOffsetY" V="-0.125"/><Cell N="PageScale" V="1" U="IN_F"/><Cell N="DrawingScale" V="1" U="IN_F"/>'
                     f'<Cell N="DrawingSizeType" V="0"/><Cell N="DrawingScaleType" V="0"/><Cell N="InhibitSnap" V="0"/>'
                     f'<Cell N="PrintPageOrientation" V="2"/></PageSheet><Rel r:id="rId{i+1}"/></Page>'
                     for i, pg in enumerate(pages))
                 + '</Pages>')
    pages_rels = (f'<?xml version="1.0" encoding="utf-8" standalone="yes"?><Relationships xmlns="{REL}">'
                  + "".join(f'<Relationship Id="rId{i+1}" Type="http://schemas.microsoft.com/visio/2010/relationships/page" Target="page{i+1}.xml"/>'
                            for i in range(len(pages)))
                  + '</Relationships>')
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", ct)
        z.writestr("_rels/.rels", rels)
        z.writestr("docProps/core.xml", core)
        z.writestr("docProps/app.xml", app)
        z.writestr("visio/document.xml", doc)
        z.writestr("visio/_rels/document.xml.rels", doc_rels)
        z.writestr("visio/windows.xml", windows)
        z.writestr("visio/pages/pages.xml", pages_xml)
        z.writestr("visio/pages/_rels/pages.xml.rels", pages_rels)
        for i, pg in enumerate(pages):
            z.writestr(f"visio/pages/page{i+1}.xml", pg.xml())
    print("wrote", out)


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "Dataverse-Security-Diagrams.vsdx")
