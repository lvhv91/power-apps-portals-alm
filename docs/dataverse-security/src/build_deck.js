// Builds Dataverse-Security-Explained.pptx
// Usage: node build_deck.js <output.pptx> <path-to-pptx-skill-apply_theme.js (optional)>
// Requires: pptxgenjs, react, react-dom, react-icons, sharp
const pptxgen = require("pptxgenjs");
const React = require("react");
const ReactDOMServer = require("react-dom/server");
const sharp = require("sharp");
const fa = require("react-icons/fa");

const OUT = process.argv[2] || "Dataverse-Security-Explained.pptx";
const APPLY_THEME = process.argv[3];

const THEME = {
  name: "Dataverse Security",
  headFontFace: "Calibri",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1A2230", lt1: "FFFFFF", dk2: "17324D", lt2: "EEF3F6",
    accent1: "0E7C7B", // teal   - in scope / granted
    accent2: "F2A93B", // amber  - ownership / highlight
    accent3: "C8414F", // coral  - denied
    accent4: "5C7FA3", // slate  - business unit level
    accent5: "3F8F5A", // green  - allowed
    accent6: "6B7686", // gray   - muted
    hlink: "0E7C7B", folHlink: "5B4B8A",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
pres.title = "How Dataverse security works";
pres.subject = "Business units, ownership, security roles, teams, column security, modernized business units";
const C = pres.SchemeColor;

// ---------- icons ----------
async function icon(name, color = "FFFFFF") {
  const svg = ReactDOMServer.renderToStaticMarkup(
    React.createElement(fa[name], { color: "#" + color, size: 256 })
  );
  const buf = await sharp(Buffer.from(svg)).resize(256, 256).png().toBuffer();
  return "image/png;base64," + buf.toString("base64");
}

// ---------- layouts ----------
const FOOT = "Dataverse security · visual guide";
pres.defineSlideMaster({
  title: "TITLE_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.8, y: 2.2, w: 8.6, h: 1.5, fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.8, y: 3.9, w: 8.4, h: 1.3, fontSize: 20, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: C.background1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.7, fontSize: 32, bold: true, color: C.text2, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.08, w: 12.1, h: 0.5, fontSize: 17, color: C.accent1, valign: "top", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: 0.6, y: 7.0, w: 6, h: 0.3, fontSize: 10, color: C.accent6, margin: 0 } } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.accent6, align: "right" },
});
pres.defineSlideMaster({
  title: "CONTENT_DARK",
  background: { color: C.text2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 0.35, w: 12.1, h: 0.7, fontSize: 32, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 1.08, w: 12.1, h: 0.5, fontSize: 17, color: C.accent2, valign: "top", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 12.2, y: 7.0, w: 0.5, h: 0.3, fontSize: 10, color: C.background2, align: "right" },
});

// ---------- helpers ----------
let objN = 0;
const nm = (p) => `${p}-${++objN}`;
function box(s, x, y, w, h, o = {}) {
  s.addShape(o.round === false ? pres.shapes.RECTANGLE : pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h,
    rectRadius: o.round === false ? undefined : (o.r ?? 0.08),
    fill: o.fill ? { color: o.fill, transparency: o.transp ?? 0 } : { color: C.background1, transparency: 100 },
    line: o.line ? { color: o.line, width: o.lw ?? 1, dashType: o.dash } : { type: "none" },
    shadow: o.shadow ? { type: "outer", color: "1A2230", opacity: 0.18, blur: 6, offset: 2, angle: 90 } : undefined,
    objectName: nm(o.name || "box"),
  });
}
function txt(s, text, x, y, w, h, o = {}) {
  s.addText(text, {
    x, y, w, h, isTextBox: true, margin: o.margin ?? 0,
    fontSize: o.size ?? 14, color: o.color ?? C.text1, bold: o.bold, italic: o.italic,
    align: o.align ?? "left", valign: o.valign ?? "top", paraSpaceAfter: o.psa,
    objectName: nm(o.name || "text"),
  });
}
function line(s, x1, y1, x2, y2, o = {}) {
  s.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1,
    line: { color: o.color ?? C.accent6, width: o.w ?? 1.5, dashType: o.dash, endArrowType: o.arrow === false ? undefined : (o.arrow ?? "triangle") },
    objectName: nm("line"),
  });
}
function circleIcon(s, img, x, y, d, fill) {
  s.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { type: "none" }, objectName: nm("icon-bg") });
  const p = d * 0.22;
  s.addImage({ data: img, x: x + p, y: y + p, w: d - 2 * p, h: d - 2 * p, altText: "icon", objectName: nm("icon") });
}
function pill(s, text, x, y, w, h, fill, color, o = {}) {
  box(s, x, y, w, h, { fill, r: h / 2, transp: o.transp, line: o.line, name: "pill" });
  txt(s, text, x, y, w, h, { size: o.size ?? 12, color, bold: o.bold ?? true, align: "center", valign: "middle" });
}
function header(s, title, lead) {
  s.addText(title, { placeholder: "title" });
  if (lead) s.addText(lead, { placeholder: "body" });
}

(async () => {
  const I = {};
  for (const n of ["FaSignInAlt", "FaUserShield", "FaSitemap", "FaUsers", "FaLock", "FaShareAlt", "FaUserTie", "FaLayerGroup",
    "FaRandom", "FaCheck", "FaUserCog", "FaFlask", "FaMask", "FaCubes", "FaUser", "FaUserFriends", "FaIdBadge", "FaBuilding"]) {
    I[n] = await icon(n);
  }

  // ===== 1. Title =====
  pres.addSection({ title: "Introduction" });
  let s = pres.addSlide({ masterName: "TITLE_DARK", sectionTitle: "Introduction" });
  s.addText("How Dataverse security works", { placeholder: "title" });
  s.addText("A visual guide to business units, record ownership, security roles, teams, sharing, column security and modernized (matrix) business units", { placeholder: "body" });
  const stack = [["FaSignInAlt", C.accent6], ["FaUserShield", C.accent4], ["FaSitemap", C.accent1], ["FaUsers", C.accent5], ["FaLock", C.accent2]];
  stack.forEach(([ic, col], i) => {
    box(s, 10.0 + i * 0.12, 1.35 + i * 0.95, 2.55, 0.8, { fill: col, transp: 0, name: "layer" });
    s.addImage({ data: I[ic], x: 10.2 + i * 0.12, y: 1.52 + i * 0.95, w: 0.46, h: 0.46, altText: "layer icon", objectName: nm("icon") });
  });
  ["Environment", "Security roles", "Business units", "Teams & sharing", "Column security"].forEach((t, i) =>
    txt(s, t, 10.8 + i * 0.12, 1.35 + i * 0.95, 1.75, 0.8, { size: 15, bold: true, color: i === 4 ? C.text1 : C.background1, valign: "middle" }));
  s.addNotes("This deck explains, layer by layer, how Microsoft Dataverse decides what a user can see and do. Every diagram is native PowerPoint shapes, so you can recolour or rearrange it. A matching Visio file holds the same core diagrams.");

  // ===== 2. Layers =====
  pres.addSection({ title: "Foundations" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Foundations" });
  header(s, "Five layers decide what a user can see", "Each layer answers one question. A user needs to pass all of them to work with a record or column.");
  const layers = [
    ["FaSignInAlt", C.accent6, "1 · Environment access", "Entra ID user, licensed, in env security group", "Can I get in?"],
    ["FaUserShield", C.accent4, "2 · Security roles", "Privileges per table × access level (depth)", "What can I do, and how far?"],
    ["FaSitemap", C.accent1, "3 · Business units & ownership", "Each record has an Owner and an Owning BU", "Which records are in scope?"],
    ["FaUsers", C.accent5, "4 · Teams, sharing & hierarchy", "Extra, additive paths to specific records", "What else was granted to me?"],
    ["FaLock", C.accent2, "5 · Column security", "Profiles guard sensitive columns, with masking", "Which fields can I see?"],
  ];
  layers.forEach(([ic, col, t, d, q], i) => {
    const y = 1.9 + i * 0.97;
    box(s, 0.6, y, 8.9, 0.85, { fill: C.background2, name: "layer-card" });
    circleIcon(s, I[ic], 0.78, y + 0.125, 0.6, col);
    txt(s, t, 1.6, y + 0.1, 4.7, 0.35, { size: 17, bold: true, color: C.text2 });
    txt(s, d, 1.6, y + 0.45, 4.7, 0.32, { size: 14 });
    txt(s, q, 6.4, y, 2.95, 0.85, { size: 15, italic: true, color: C.accent1, valign: "middle" });
  });
  box(s, 9.85, 1.9, 2.85, 4.73, { fill: C.text2, name: "callout" });
  txt(s, "Additive", 10.1, 2.1, 2.4, 0.55, { size: 28, bold: true, color: C.accent2 });
  txt(s, [
    { text: "Roles, teams, shares and hierarchy are combined. The most permissive grant wins.", options: { breakLine: true } },
    { text: "There is no deny privilege. To take access away, remove the grant.", options: { breakLine: true } },
    { text: "System Administrator bypasses role and column checks.", options: {} },
  ], 10.1, 2.8, 2.4, 3.6, { size: 14, color: C.background1, psa: 10 });
  s.addNotes("Dataverse security is additive: each role, team membership, share or hierarchy relationship can only add access. Nothing subtracts it except column security, which narrows what can be seen inside records you can already open.");

  // ===== 3. BU hierarchy =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Foundations" });
  header(s, "Business units form a security tree", "Business units (BUs) divide users and data into security boundaries under one root.");
  const node = (label, sub, x, y, w, fill, tc) => {
    box(s, x, y, w, 0.8, { fill, shadow: true, name: "bu" });
    txt(s, [{ text: label, options: { bold: true, fontSize: 16, breakLine: true } }, { text: sub, options: { fontSize: 12 } }], x, y, w, 0.8, { color: tc, align: "center", valign: "middle" });
  };
  node("Contoso", "Root business unit", 3.2, 2.0, 2.6, C.text2, C.background1);
  node("Sales", "Business unit", 0.8, 3.55, 2.2, C.accent1, C.background1);
  node("Service", "Business unit", 3.4, 3.55, 2.2, C.accent1, C.background1);
  node("Finance", "Business unit", 6.0, 3.55, 2.2, C.accent1, C.background1);
  node("Sales EMEA", "Child BU", 0.6, 5.3, 1.75, C.background2, C.text2);
  node("Sales Americas", "Child BU", 2.55, 5.3, 1.85, C.background2, C.text2);
  const L = { color: C.accent6, w: 1.5, arrow: false };
  line(s, 4.5, 2.8, 4.5, 3.55, L); line(s, 1.9, 3.175, 7.1, 3.175, L);
  line(s, 1.9, 3.175, 1.9, 3.55, L); line(s, 7.1, 3.175, 7.1, 3.55, L);
  line(s, 1.9, 4.35, 1.9, 4.825, L); line(s, 1.475, 4.825, 3.475, 4.825, L);
  line(s, 1.475, 4.825, 1.475, 5.3, L); line(s, 3.475, 4.825, 3.475, 5.3, L);
  [["One root", "Every environment has exactly one root BU. You can't delete it."],
   ["Everyone belongs somewhere", "Each user and team belongs to exactly one business unit."],
   ["A default team per BU", "Created automatically and always contains every user in the BU."],
   ["Boundary, not org chart", "Design BUs around who must not see whose data."]].forEach(([h, b], i) => {
    const y = 1.9 + i * 1.22;
    box(s, 8.9, y, 3.8, 1.1, { fill: C.background2, name: "fact" });
    txt(s, h, 9.1, y + 0.12, 3.45, 0.32, { size: 15, bold: true, color: C.text2 });
    txt(s, b, 9.1, y + 0.45, 3.45, 0.6, { size: 14 });
  });
  s.addNotes("The BU tree is the backbone. Security roles with Business Unit or Parent: Child access use this tree to decide which records a user reaches. Keep it shallow and build it around data separation needs, not the HR org chart.");

  // ===== 4. Access levels =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Foundations" });
  header(s, "Access level sets how far a privilege reaches", "Every privilege in a role has a depth. Here the user's role is assigned from BU A.");
  const lv = [
    ["None", "", "No access to this table, not even your own records.", []],
    ["User", "Basic", "Records you own, your teams own, or that are shared with you.", ["own"]],
    ["Business Unit", "Local", "Every record whose owning BU is the role's BU.", ["A"]],
    ["Parent: Child BU", "Deep", "The role's BU and every BU below it.", ["A", "A1"]],
    ["Organization", "Global", "All records in the environment, in any BU.", ["Root", "A", "A1", "B"]],
  ];
  lv.forEach(([name, aka, desc, on], i) => {
    const x0 = 0.56 + i * 2.47;
    box(s, x0, 1.9, 2.33, 4.35, { fill: C.background2, name: "level-card" });
    const pos = { Root: [x0 + 0.855, 2.15], A: [x0 + 0.29, 2.8], B: [x0 + 1.42, 2.8], A1: [x0 + 0.29, 3.45] };
    const LL = { color: C.accent6, w: 1, arrow: false };
    line(s, x0 + 1.165, 2.49, x0 + 0.6, 2.8, LL); line(s, x0 + 1.165, 2.49, x0 + 1.73, 2.8, LL); line(s, x0 + 0.6, 3.14, x0 + 0.6, 3.45, LL);
    Object.entries(pos).forEach(([k, [nx, ny]]) => {
      const inScope = on.includes(k);
      const own = on.includes("own") && k === "A";
      const fill = own ? C.accent2 : inScope ? C.accent1 : C.background1;
      box(s, nx, ny, 0.62, 0.34, { fill, line: inScope || own ? undefined : C.accent6, lw: 0.75, r: 0.05, name: "mini-bu" });
      txt(s, k, nx, ny, 0.62, 0.34, { size: 12, bold: true, align: "center", valign: "middle", color: own ? C.text1 : inScope ? C.background1 : C.accent6 });
    });
    s.addShape(pres.shapes.OVAL, { x: x0 + 0.2, y: 2.71, w: 0.18, h: 0.18, fill: { color: C.accent3 }, line: { color: C.background1, width: 1 }, objectName: nm("user-dot") });
    txt(s, name, x0 + 0.18, 4.0, 2.0, 0.38, { size: 18, bold: true, color: C.text2 });
    txt(s, aka ? `also called ${aka}` : "no access", x0 + 0.18, 4.38, 2.0, 0.28, { size: 12, color: C.accent6, italic: true });
    txt(s, desc, x0 + 0.18, 4.75, 2.0, 1.4, { size: 14 });
  });
  s.addShape(pres.shapes.OVAL, { x: 0.6, y: 6.47, w: 0.18, h: 0.18, fill: { color: C.accent3 }, line: { type: "none" }, objectName: nm("legend") });
  txt(s, [
    { text: "User's role BU     ", options: { bold: true } },
    { text: "Teal = all records in that BU · Amber = only records you own.  With modernized BUs, depth is measured from the BU the role was assigned from, not the user's own BU." },
  ], 0.88, 6.35, 11.9, 0.45, { size: 13, valign: "middle" });
  s.addNotes("Access levels: None, User (Basic), Business Unit (Local), Parent: Child Business Units (Deep), Organization (Global). The red dot marks the BU the role was assigned from. In the classic model that is always the user's own BU; with modernized business units it can be any BU.");

  // ===== 5. Security role anatomy =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Foundations" });
  header(s, "A security role is a grid: privileges × tables × depth", "Example role: Salesperson");
  const privs = ["Create", "Read", "Write", "Delete", "Append", "Append To", "Assign", "Share"];
  const rows = [
    ["Account", "UBUUBBUU"], ["Contact", "UBUUBBUU"], ["Opportunity", "UPUUUUUU"], ["Case", "-O------"], ["Invoice", "-B------"],
  ];
  const lvl = { U: [C.accent2, C.text1], B: [C.accent4, C.background1], P: [C.accent1, C.background1], O: [C.text2, C.background1] };
  privs.forEach((p, j) => txt(s, p, 2.5 + j * 0.8, 1.95, 0.8, 0.45, { size: 12, bold: true, color: C.text2, align: "center", valign: "bottom" }));
  rows.forEach(([t, code], i) => {
    const y = 2.45 + i * 0.6;
    if (i % 2 === 0) box(s, 0.6, y, 8.3, 0.6, { fill: C.background2, round: false, name: "row" });
    txt(s, t, 0.75, y, 1.7, 0.6, { size: 15, bold: true, color: C.text2, valign: "middle" });
    [...code].forEach((c, j) => {
      const cx = 2.5 + j * 0.8 + 0.19, cy = y + 0.09;
      if (c === "-") {
        s.addShape(pres.shapes.OVAL, { x: cx, y: cy, w: 0.42, h: 0.42, fill: { color: C.background1 }, line: { color: C.accent6, width: 0.75 }, objectName: nm("none") });
      } else {
        s.addShape(pres.shapes.OVAL, { x: cx, y: cy, w: 0.42, h: 0.42, fill: { color: lvl[c][0] }, line: { type: "none" }, objectName: nm("lvl") });
        txt(s, c, cx, cy, 0.42, 0.42, { size: 12, bold: true, align: "center", valign: "middle", color: lvl[c][1] });
      }
    });
  });
  [["-", "None"], ["U", "User"], ["B", "Business Unit"], ["P", "Parent: Child"], ["O", "Organization"]].forEach(([c, l], k) => {
    const x = 0.75 + k * 1.65;
    if (c === "-") s.addShape(pres.shapes.OVAL, { x, y: 5.6, w: 0.32, h: 0.32, fill: { color: C.background1 }, line: { color: C.accent6, width: 0.75 }, objectName: nm("legend") });
    else { s.addShape(pres.shapes.OVAL, { x, y: 5.6, w: 0.32, h: 0.32, fill: { color: lvl[c][0] }, line: { type: "none" }, objectName: nm("legend") }); txt(s, c, x, 5.6, 0.32, 0.32, { size: 10, bold: true, align: "center", valign: "middle", color: lvl[c][1] }); }
    txt(s, l, x + 0.4, 5.6, 1.2, 0.32, { size: 13, valign: "middle" });
  });
  txt(s, "Append: attach other records to this one · Append To: let this record be attached to · Assign: change the owner · Share: grant access to others", 0.75, 6.1, 8.2, 0.6, { size: 13, color: C.accent6 });
  box(s, 9.3, 1.9, 3.45, 4.8, { fill: C.text2, name: "facts" });
  txt(s, "Good to know", 9.55, 2.05, 3.0, 0.45, { size: 18, bold: true, color: C.accent2 });
  txt(s, [
    { text: "Assigned to users or teams", options: { bold: true, breakLine: true } },
    { text: "Roles on a team apply to its members.", options: { breakLine: true } },
    { text: "Assigned from a business unit", options: { bold: true, breakLine: true } },
    { text: "That BU anchors the access level.", options: { breakLine: true } },
    { text: "Roles combine", options: { bold: true, breakLine: true } },
    { text: "The highest depth across all roles wins.", options: { breakLine: true } },
    { text: "Not only tables", options: { bold: true, breakLine: true } },
    { text: "Also holds feature privileges such as Export to Excel or Bulk delete.", options: {} },
  ], 9.55, 2.55, 3.0, 4.0, { size: 14, color: C.background1, psa: 4 });
  s.addNotes("Read the grid row by row. Salesperson can read all accounts in their BU but only edit, delete, assign and share the ones they own. They can read every case in the organization but can't change one. Append and Append To are needed together to link records, for example a contact to an account.");

  // ===== 6. Record ownership =====
  pres.addSection({ title: "Ownership and business units" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Ownership and business units" });
  header(s, "Every record carries two security stamps", "Owner says who owns the record. Owning Business Unit says where it lives in the BU tree.");
  box(s, 0.6, 1.95, 4.7, 3.55, { fill: C.background1, line: C.accent6, lw: 0.75, shadow: true, name: "record" });
  box(s, 0.6, 1.95, 4.7, 0.6, { fill: C.text2, round: false, name: "record-head" });
  txt(s, "Account  ·  Fabrikam Ltd", 0.8, 1.95, 4.3, 0.6, { size: 17, bold: true, color: C.background1, valign: "middle" });
  const fields = [["Account name", "Fabrikam Ltd", null], ["Owner", "Ana Silva (user)", C.accent2], ["Owning Business Unit", "Sales EMEA", C.accent1], ["Annual revenue", "€2.4M", null], ["Created by", "Ben Okafor", null]];
  fields.forEach(([k, v, hi], i) => {
    const y = 2.7 + i * 0.55;
    if (hi) box(s, 0.75, y, 4.4, 0.48, { fill: hi, transp: 75, r: 0.05, name: "field-hi" });
    txt(s, k, 0.9, y, 2.0, 0.48, { size: 14, color: C.accent6, valign: "middle" });
    txt(s, v, 2.95, y, 2.15, 0.48, { size: 14, bold: !!hi, valign: "middle" });
  });
  box(s, 6.0, 1.95, 6.75, 1.25, { fill: C.accent2, transp: 78, name: "owner-card" });
  txt(s, "Owner: a user or a team", 6.25, 2.05, 6.3, 0.38, { size: 17, bold: true, color: C.text2 });
  txt(s, "Drives User-level access, sharing and Assign. Changing the owner is an Assign operation.", 6.25, 2.45, 6.3, 0.7, { size: 14 });
  box(s, 6.0, 3.4, 6.75, 1.25, { fill: C.accent1, transp: 82, name: "obu-card" });
  txt(s, "Owning Business Unit", 6.25, 3.5, 6.3, 0.38, { size: 17, bold: true, color: C.text2 });
  txt(s, "Drives Business Unit, Parent: Child and Organization access. Classic: always the owner's BU. Modernized: can be set on its own.", 6.25, 3.9, 6.3, 0.7, { size: 14 });
  line(s, 5.15, 3.5, 6.0, 2.6, { color: C.accent2, w: 2 });
  line(s, 5.15, 4.05, 6.0, 4.05, { color: C.accent1, w: 2 });
  box(s, 6.0, 4.85, 3.3, 1.3, { fill: C.background2, name: "type-card" });
  txt(s, [{ text: "User or team owned tables", options: { bold: true, breakLine: true, color: C.text2 } }, { text: "Have Owner + Owning BU. All access levels apply." }], 6.2, 4.95, 2.95, 1.1, { size: 14 });
  box(s, 9.45, 4.85, 3.3, 1.3, { fill: C.background2, name: "type-card" });
  txt(s, [{ text: "Organization owned tables", options: { bold: true, breakLine: true, color: C.text2 } }, { text: "No owner. Only None or Organization access." }], 9.65, 4.95, 2.95, 1.1, { size: 14 });
  box(s, 0.6, 6.3, 12.15, 0.55, { fill: C.accent4, transp: 85, name: "note" });
  txt(s, "Classic behaviour: assign this account to Ben in Service, and its Owning BU moves to Service too. Sales EMEA users lose BU-level access to it.", 0.8, 6.3, 11.8, 0.55, { size: 14, valign: "middle" });
  s.addNotes("The owner and owningbusinessunit columns are the two values Dataverse checks against your role. User-level privileges compare against the owner. BU, Parent: Child and Org levels compare against the owning business unit.");

  // ===== 7. Classic vs modernized =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Ownership and business units" });
  header(s, "Classic vs. modernized business units", "Modernized BUs separate who you are from what data you can reach.");
  const col = (x0, modern) => {
    pill(s, modern ? "Modernized · matrix" : "Classic · hierarchical", x0, 1.85, 2.9, 0.42, modern ? C.accent1 : C.accent6, C.background1, { size: 14 });
    box(s, x0 + 1.55, 2.5, 2.8, 0.6, { fill: C.text2, name: "root" });
    txt(s, modern ? [{ text: "Root BU", options: { bold: true } }, { text: "  ·  Ana lives here" }] : [{ text: "Root BU", options: { bold: true } }],
      x0 + 1.55, 2.5, 2.8, 0.6, { size: 14, color: C.background1, align: "center", valign: "middle" });
    [["Sales", 0.2, true], ["Service", 3.1, modern]].forEach(([b, dx, ok]) => {
      const bx = x0 + dx;
      box(s, bx, 3.65, 2.6, 1.3, { fill: ok ? C.accent1 : C.background2, transp: ok ? 85 : 0, line: ok ? C.accent1 : C.accent6, lw: 1, name: "bu" });
      txt(s, b + " BU", bx + 0.15, 3.68, 2.3, 0.3, { size: 14, bold: true, color: C.text2 });
      [0.15, 1.35].forEach((rx, k) => {
        box(s, bx + rx, 4.43, 1.1, 0.38, { fill: ok ? C.accent1 : C.background1, line: ok ? undefined : C.accent6, lw: 0.75, r: 0.05, name: "rec" });
        txt(s, ok ? `Account ${k + 1}` : "No access", bx + rx, 4.43, 1.1, 0.38, { size: 11, bold: true, align: "center", valign: "middle", color: ok ? C.background1 : C.accent6 });
      });
    });
    if (!modern) {
      line(s, x0 + 2.4, 3.1, x0 + 1.5, 3.65, { arrow: false, w: 1.25 });
      line(s, x0 + 3.5, 3.1, x0 + 4.4, 3.65, { arrow: false, w: 1.25 });
      pill(s, "Ana · role from Sales", x0 + 0.35, 3.98, 2.3, 0.36, C.accent2, C.text1, { size: 11 });
    } else {
      line(s, x0 + 2.4, 3.1, x0 + 1.5, 3.65, { color: C.accent2, w: 2.25 });
      line(s, x0 + 3.5, 3.1, x0 + 4.4, 3.65, { color: C.accent2, w: 2.25 });
      pill(s, "role from Sales", x0 + 0.35, 3.98, 2.3, 0.36, C.accent2, C.text1, { size: 11 });
      pill(s, "role from Service", x0 + 3.25, 3.98, 2.3, 0.36, C.accent2, C.text1, { size: 11 });
    }
    const pts = modern
      ? ["Users can sit in any BU, for example the root", "Roles assigned from any BU, each scoping that BU's data", "Owning BU picked on create. It can stay put when the owner changes"]
      : ["Users get roles only from their own BU", "Owning BU always follows the owner", "Cross-BU access needs owner teams or sharing"];
    txt(s, pts.map((p, k) => ({ text: p, options: { bullet: true, breakLine: k < pts.length - 1 } })), x0, 5.15, 5.9, 1.6, { size: 14, psa: 6 });
  };
  col(0.6, false); col(6.85, true);
  s.addShape(pres.shapes.LINE, { x: 6.6, y: 1.9, w: 0, h: 4.85, line: { color: C.background2, width: 1.5 }, objectName: nm("divider") });
  s.addNotes("Turn on 'Record ownership across business units' in the Power Platform admin center (Settings > Product > Features). This is the switch for the matrix data access structure. After that, assigning a role asks which BU it comes from. Microsoft's guidance is to keep users in the root BU and grant data access with roles from each BU, often through Entra group teams.");

  // ===== 8. Modernized in practice =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Ownership and business units" });
  header(s, "Modernized BUs in practice: one user, many scopes", "What matters is the BU each role comes from. Ana's own BU no longer decides her reach.");
  box(s, 0.6, 1.85, 8.2, 0.65, { fill: C.background2, name: "user" });
  circleIcon(s, I.FaUser, 0.72, 1.9, 0.55, C.accent2);
  txt(s, [{ text: "Ana Silva", options: { bold: true, color: C.text2 } }, { text: "   ·   Business unit: Contoso (root)" }], 1.4, 1.85, 7.2, 0.65, { size: 16, valign: "middle" });
  const hdr = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } });
  s.addTable([
    [hdr("Role"), hdr("Assigned from BU"), hdr("Account access level"), hdr("Ana can…")],
    ["Basic User", "Contoso (root)", "User", "Run apps, own records, user settings"],
    ["Salesperson", "Sales EMEA", "Business Unit", "Read and edit all EMEA accounts"],
    ["Salesperson", "Sales Americas", "Business Unit", "Read and edit all Americas accounts"],
    ["Service Reader", "Service", "Parent: Child (Read)", "Read accounts in Service and its child BUs"],
  ], { x: 0.6, y: 2.7, w: 8.2, colW: [1.8, 1.8, 2.0, 2.6], fontSize: 14, color: HEX.dk1, valign: "middle", rowH: 0.52, border: { type: "solid", pt: 0.75, color: "D5DDE5" }, fill: { color: HEX.lt1 }, objectName: nm("table") });
  box(s, 0.6, 5.65, 8.2, 0.95, { fill: C.accent1, transp: 85, name: "result" });
  txt(s, [{ text: "Net effect: ", options: { bold: true, color: C.text2 } }, { text: "Ana works across three BUs without owner teams or sharing, and she still can't see Finance records." }], 0.8, 5.65, 7.8, 0.95, { size: 15, valign: "middle" });
  box(s, 9.2, 1.85, 3.55, 4.75, { fill: C.text2, name: "howto" });
  txt(s, "To make it work", 9.45, 2.0, 3.1, 0.45, { size: 18, bold: true, color: C.accent2 });
  txt(s, [
    { text: "Turn on Record ownership across business units (PPAC › Settings › Features)", options: { bullet: { type: "number" }, breakLine: true } },
    { text: "Grant Append To on the Business Unit table (BU level) so users can set Owning BU", options: { bullet: { type: "number" }, breakLine: true } },
    { text: "Add Owning Business Unit to forms and views", options: { bullet: { type: "number" }, breakLine: true } },
    { text: "Keep a role from the user's own BU that has user-settings privileges", options: { bullet: { type: "number" } } },
  ], 9.45, 2.5, 3.1, 4.0, { size: 14, color: C.background1, psa: 8 });
  s.addNotes("The same role, Salesperson, can be assigned more than once from different BUs. Each copy gives its access level relative to the BU it was assigned from. Users still need a role from their own BU with the user-settings privileges (see Basic User) to run model-driven apps. A user can own a record in any BU if one of their roles gives Read on that table.");

  // ===== 9. Teams =====
  pres.addSection({ title: "Extending access" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Extending access" });
  header(s, "Teams: four ways to group access", "Assign roles and records to teams, not individuals. Membership then drives access.");
  const teams = [
    ["FaBuilding", C.accent4, "Default BU team", "Yes", "Yes", "Automatic: all users in the BU", "Give a whole BU a role at once"],
    ["FaUsers", C.accent1, "Owner team", "Yes", "Yes", "Managed manually", "Shared ownership of records by a group"],
    ["FaUserFriends", C.accent2, "Access team", "No", "No", "Manual, or per record from a template", "Ad-hoc collaboration on single records"],
    ["FaIdBadge", C.accent5, "Entra group team", "Yes*", "Yes", "Synced from an Entra security or M365 group", "Role assignment governed in Entra ID"],
  ];
  teams.forEach(([ic, colr, t, owns, roles, mem, use], i) => {
    const x = 0.6 + i * 3.07;
    box(s, x, 1.85, 2.9, 3.5, { fill: C.background2, name: "team-card" });
    circleIcon(s, I[ic], x + 0.2, 2.0, 0.6, colr);
    txt(s, t, x + 0.9, 2.0, 1.9, 0.6, { size: 17, bold: true, color: C.text2, valign: "middle" });
    [["Owns records", owns], ["Has security roles", roles]].forEach(([k, v], r) => {
      const y = 2.8 + r * 0.48;
      txt(s, k, x + 0.2, y, 1.6, 0.38, { size: 14, valign: "middle" });
      pill(s, v, x + 1.95, y, 0.75, 0.38, v.startsWith("Yes") ? C.accent5 : C.accent3, C.background1, { size: 12 });
    });
    txt(s, [{ text: "Membership", options: { bold: true, breakLine: true, color: C.text2 } }, { text: mem }], x + 0.2, 3.8, 2.55, 0.8, { size: 14 });
    txt(s, use, x + 0.2, 4.65, 2.55, 0.62, { size: 13, italic: true, color: C.accent1 });
  });
  box(s, 0.6, 5.55, 12.12, 1.2, { fill: C.text2, name: "inherit" });
  txt(s, "Member's privilege inheritance (owner team setting)", 0.85, 5.62, 11.6, 0.35, { size: 15, bold: true, color: C.accent2 });
  txt(s, [{ text: "Team privileges only: ", options: { bold: true } }, { text: "members act through the team. Records must be owned by or shared with the team." }], 0.85, 6.0, 5.6, 0.7, { size: 13, color: C.background1 });
  txt(s, [{ text: "Direct User (Basic) access level and team privileges: ", options: { bold: true } }, { text: "members also get the team role's User-level privileges for themselves, e.g. to create records they own." }], 6.6, 6.0, 5.95, 0.7, { size: 13, color: C.background1 });
  s.addNotes("* An Entra group team can be an owner team (owns records, has roles) or an access team. With modernized BUs, a common pattern is one Entra group team per BU, holding that BU's role. Users then join the matching Entra group to get that BU's data.");

  // ===== 10. Sharing & hierarchy =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Extending access" });
  header(s, "Sharing and hierarchy add record-level exceptions", "Both open specific records. Neither works unless a role already gives the privilege.");
  pill(s, "Sharing", 0.6, 1.85, 1.8, 0.42, C.accent2, C.text1, { size: 14 });
  box(s, 0.8, 2.85, 2.5, 0.95, { fill: C.text2, shadow: true, name: "record" });
  txt(s, [{ text: "Opportunity #1042", options: { bold: true, breakLine: true } }, { text: "Owner: Ana", options: { fontSize: 12 } }], 0.8, 2.85, 2.5, 0.95, { size: 14, color: C.background1, align: "center", valign: "middle" });
  box(s, 4.0, 2.4, 2.2, 0.6, { fill: C.accent2, transp: 70, name: "user" });
  txt(s, "Ben (user)", 4.0, 2.4, 2.2, 0.6, { size: 14, bold: true, align: "center", valign: "middle" });
  box(s, 4.0, 3.65, 2.2, 0.6, { fill: C.accent2, transp: 70, name: "team" });
  txt(s, "Bid team (access team)", 4.0, 3.65, 2.2, 0.6, { size: 14, bold: true, align: "center", valign: "middle" });
  line(s, 3.3, 3.15, 4.0, 2.7, { color: C.accent2, w: 2 });
  line(s, 3.3, 3.5, 4.0, 3.95, { color: C.accent2, w: 2 });
  txt(s, "Read · Write", 3.0, 2.25, 1.0, 0.3, { size: 11, color: C.accent6, align: "center" });
  txt(s, "Read · Append", 2.95, 4.05, 1.1, 0.3, { size: 11, color: C.accent6, align: "center" });
  const sb = ["Needs the Share privilege. You can only share rights you hold", "The recipient still needs that privilege in a role (at least User level)", "Many shares bloat the PrincipalObjectAccess table. Prefer BUs and teams"];
  txt(s, sb.map((p, k) => ({ text: p, options: { bullet: true, breakLine: k < sb.length - 1 } })), 0.6, 5.25, 5.8, 1.5, { size: 14, psa: 6 });
  s.addShape(pres.shapes.LINE, { x: 6.6, y: 1.9, w: 0, h: 4.85, line: { color: C.background2, width: 1.5 }, objectName: nm("divider") });
  pill(s, "Hierarchy security", 6.85, 1.85, 2.4, 0.42, C.accent4, C.background1, { size: 14 });
  const org = (t, x, y, w, fill, tc) => { box(s, x, y, w, 0.55, { fill, shadow: true, name: "person" }); txt(s, t, x, y, w, 0.55, { size: 14, bold: true, color: tc, align: "center", valign: "middle" }); };
  org("Carla · VP", 8.6, 2.45, 2.0, C.text2, C.background1);
  org("Dev · Manager", 8.6, 3.3, 2.0, C.accent4, C.background1);
  org("Ana · Rep", 7.35, 4.15, 1.7, C.background2, C.text2);
  org("Ben · Rep", 10.15, 4.15, 1.7, C.background2, C.text2);
  line(s, 9.6, 3.0, 9.6, 3.3, { arrow: false });
  line(s, 9.1, 3.85, 8.3, 4.15, { color: C.accent4, w: 2 });
  line(s, 10.1, 3.85, 10.9, 4.15, { color: C.accent4, w: 2 });
  line(s, 8.6, 2.72, 7.9, 4.15, { color: C.accent6, dash: "dash", w: 1.5 });
  line(s, 10.6, 2.72, 11.3, 4.15, { color: C.accent6, dash: "dash", w: 1.5 });
  line(s, 7.0, 4.95, 7.5, 4.95, { color: C.accent4, w: 2, arrow: false });
  txt(s, "read & write (direct manager)", 7.6, 4.8, 2.4, 0.3, { size: 12, color: C.accent4, bold: true, valign: "middle" });
  line(s, 10.0, 4.95, 10.5, 4.95, { color: C.accent6, w: 1.5, dash: "dash", arrow: false });
  txt(s, "read-only (higher levels)", 10.6, 4.8, 2.2, 0.3, { size: 12, color: C.accent6, valign: "middle" });
  const hb = ["Manager hierarchy or position hierarchy (pick one per environment)", "Direct manager gets read and write. Higher managers get read-only", "Set the depth. Users still need at least User-level privileges"];
  txt(s, hb.map((p, k) => ({ text: p, options: { bullet: true, breakLine: k < hb.length - 1 } })), 6.85, 5.25, 5.9, 1.5, { size: 14, psa: 6 });
  s.addNotes("Sharing grants per-record access to a user or team through the PrincipalObjectAccess table. Hierarchy security lets managers reach their reports' records based on the Manager field on the user, or on position. Neither can give a privilege that the person's roles don't already include.");

  // ===== 11. Column security =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Extending access" });
  header(s, "Column security guards sensitive fields", "Column security profiles grant Read, Read unmasked, Create and Update on secured columns.");
  box(s, 0.6, 1.95, 2.7, 3.3, { fill: C.text2, shadow: true, name: "column" });
  circleIcon(s, I.FaLock, 0.8, 2.15, 0.6, C.accent2);
  txt(s, [
    { text: "Contact › Mobile phone", options: { bold: true, fontSize: 16, breakLine: true } },
    { text: " ", options: { breakLine: true, fontSize: 6 } },
    { text: "Column security: On", options: { breakLine: true } },
    { text: "Masking rule: phone number", options: {} },
  ], 0.8, 2.9, 2.35, 2.2, { size: 14, color: C.background1 });
  const prof = (y, title, who, perms) => {
    box(s, 3.75, y, 4.3, 1.55, { fill: C.background2, name: "profile" });
    txt(s, [{ text: title, options: { bold: true, color: C.text2 } }, { text: "  ·  " + who, options: { color: C.accent6, fontSize: 12 } }], 3.9, y + 0.08, 4.0, 0.4, { size: 15, valign: "middle" });
    perms.forEach(([k, v, ok], j) => {
      const px = 3.9 + j * 1.0;
      box(s, px, y + 0.6, 0.92, 0.75, { fill: ok ? C.accent5 : C.background1, line: ok ? undefined : C.accent3, lw: 1, r: 0.06, name: "perm" });
      txt(s, [{ text: k, options: { fontSize: 11, breakLine: true } }, { text: v, options: { bold: true, fontSize: 12 } }], px, y + 0.6, 0.92, 0.75, { align: "center", valign: "middle", color: ok ? C.background1 : C.accent3 });
    });
  };
  prof(1.95, "Sales Manager profile", "team", [["Read", "Allowed", true], ["Unmasked", "No", false], ["Create", "No", false], ["Update", "No", false]]);
  prof(3.7, "Vice President profile", "users", [["Read", "Allowed", true], ["Unmasked", "1 record", true], ["Create", "Allowed", true], ["Update", "Allowed", true]]);
  line(s, 3.3, 3.2, 3.75, 2.72, { color: C.accent2, w: 2 });
  line(s, 3.3, 3.95, 3.75, 4.47, { color: C.accent2, w: 2 });
  txt(s, "What each person sees", 8.5, 1.9, 4.25, 0.4, { size: 15, bold: true, color: C.text2 });
  [["Salesperson (no profile)", "🔒 ********", "Locked: value hidden", C.accent3],
   ["Sales manager", "***-***-4821", "Masked value", C.accent2],
   ["Vice president", "+1 425 555 4821", "Masked in grids; revealed per record on the form (audited)", C.accent5]].forEach(([who, val, sub, colr], i) => {
    const y = 2.35 + i * 0.98;
    box(s, 8.5, y, 4.25, 0.88, { fill: colr, transp: 85, name: "sees" });
    txt(s, who, 8.65, y + 0.06, 2.2, 0.35, { size: 13, bold: true, color: C.text2 });
    txt(s, val, 10.6, y + 0.06, 2.05, 0.35, { size: 14, bold: true, align: "right" });
    txt(s, sub, 8.65, y + 0.44, 4.0, 0.4, { size: 12, color: C.accent6 });
  });
  [["Record access comes first", "Column security only narrows what a role already lets you open."],
   ["Admins see everything", "System administrators always see secured columns. Test with real personas."],
   ["Masking is a managed-environment feature", "Reveal requests are audited. Grant 'All records' unmasked only to back-end services."]].forEach(([h, b], i) => {
    const x = 0.6 + i * 4.08;
    box(s, x, 5.5, 3.95, 1.25, { fill: C.background2, name: "note" });
    txt(s, [{ text: h, options: { bold: true, color: C.text2, breakLine: true } }, { text: b }], x + 0.18, 5.58, 3.6, 1.1, { size: 13 });
  });
  s.addNotes("A secured column is hidden from everyone except system administrators until a column security profile grants access. Profiles are assigned to users or teams. With a masking rule, Read shows the masked value, and Read unmasked (One record or All records) controls who may request the real value. Field sharing can also grant column access on a single record.");

  // ===== 12. Decision flow =====
  pres.addSection({ title: "Putting it together" });
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Putting it together" });
  header(s, "How Dataverse answers \"Can Ana read this account?\"", "Every path is checked and the first yes wins. Column security then filters the columns.");
  box(s, 3.75, 1.85, 9.0, 0.6, { fill: C.accent5, name: "granted" });
  txt(s, "✓  Access granted. Then column security filters any secured columns", 3.75, 1.85, 9.0, 0.6, { size: 16, bold: true, color: C.background1, align: "center", valign: "middle" });
  const qs = [
    "Does any role (her own or via a team) grant Read on Account?",
    "Is the record inside that role's access level scope (owner, owner team, or owning BU in reach)?",
    "Is the record shared with Ana or one of her teams?",
    "Does hierarchy security make Ana a manager of the owner?",
  ];
  qs.forEach((q, i) => {
    const x = 0.6 + i * 3.15;
    box(s, x, 3.05, 2.4, 1.75, { fill: C.background1, line: C.accent4, lw: 1.5, shadow: true, name: "question" });
    s.addShape(pres.shapes.OVAL, { x: x - 0.12, y: 2.9, w: 0.42, h: 0.42, fill: { color: C.accent4 }, line: { type: "none" }, objectName: nm("num") });
    txt(s, String(i + 1), x - 0.12, 2.9, 0.42, 0.42, { size: 14, bold: true, color: C.background1, align: "center", valign: "middle" });
    txt(s, q, x + 0.15, 3.15, 2.1, 1.55, { size: 14, valign: "middle" });
    if (i < 3) {
      line(s, x + 2.4, 3.92, x + 3.15, 3.92, { color: i === 0 ? C.accent5 : C.accent6, w: 2 });
      txt(s, i === 0 ? "Yes" : "No", x + 2.4, 3.55, 0.75, 0.3, { size: 12, bold: true, align: "center", color: i === 0 ? C.accent5 : C.accent3 });
    }
    if (i > 0) {
      line(s, x + 1.2, 3.05, x + 1.2, 2.45, { color: C.accent5, w: 2 });
      txt(s, "Yes", x + 1.3, 2.55, 0.5, 0.3, { size: 12, bold: true, color: C.accent5 });
    }
    if (i === 0 || i === 3) {
      line(s, x + 1.2, 4.8, x + 1.2, 5.35, { color: C.accent3, w: 2 });
      txt(s, "No", x + 1.3, 4.9, 0.5, 0.3, { size: 12, bold: true, color: C.accent3 });
      box(s, x, 5.35, 2.4, 0.55, { fill: C.accent3, name: "denied" });
      txt(s, "✕  Access denied", x, 5.35, 2.4, 0.55, { size: 15, bold: true, color: C.background1, align: "center", valign: "middle" });
    }
  });
  box(s, 3.75, 5.35, 5.55, 1.35, { fill: C.background2, name: "note" });
  txt(s, [{ text: "Why step 1 comes first: ", options: { bold: true, color: C.text2 } }, { text: "sharing and hierarchy can't give a privilege that no role holds. Without at least User-level Read, every other path fails." }], 3.95, 5.4, 5.2, 1.25, { size: 14, valign: "middle" });
  s.addNotes("Use this as a troubleshooting checklist. Most 'why can't I see this record?' tickets come from step 1 (no role or wrong BU on the role) or step 2 (the record's owning BU is outside the role's depth). With modernized BUs, check which BU each role was assigned from.");

  // ===== 13. Recommendations =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Putting it together" });
  header(s, "Design recommendations", "Patterns that keep Dataverse security easy to understand and fast.");
  [["FaSitemap", C.accent1, "Keep the BU tree shallow", "Model data-separation boundaries, not the org chart. Every extra level adds admin cost."],
   ["FaRandom", C.accent2, "Use modernized BUs for matrix", "Roles from several BUs replace many owner teams and shares."],
   ["FaIdBadge", C.accent5, "Assign roles to Entra group teams", "Let Entra group membership drive access. Avoid per-user role assignment."],
   ["FaUserShield", C.accent4, "Least privilege, by persona", "Build roles per job, start from Basic User, and add only what each persona needs."],
   ["FaMask", C.accent3, "Use column security sparingly", "Secure and mask truly sensitive data. Each secured column adds checks."],
   ["FaFlask", C.text2, "Test as a real user", "System Administrator bypasses checks. Validate with non-admin persona accounts."]].forEach(([ic, colr, h, b], i) => {
    const x = 0.6 + (i % 3) * 4.1, y = 1.85 + Math.floor(i / 3) * 2.45;
    box(s, x, y, 3.9, 2.25, { fill: C.background2, name: "tip" });
    circleIcon(s, I[ic], x + 0.25, y + 0.25, 0.6, colr);
    txt(s, h, x + 0.25, y + 0.98, 3.45, 0.38, { size: 17, bold: true, color: C.text2 });
    txt(s, b, x + 0.25, y + 1.38, 3.45, 0.8, { size: 14 });
  });
  s.addNotes("Fewer BUs, fewer shares and team-based role assignment give better performance and simpler audits.");

  // ===== 14. Settings reference =====
  s = pres.addSlide({ masterName: "CONTENT", sectionTitle: "Putting it together" });
  header(s, "Settings reference for modernized business units", "Turn the feature on in the admin center. Use the Organization Settings editor (OrgDBOrgSettings) to fine-tune it.");
  const th = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } });
  const st = (a, b) => [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { fontSize: 12, color: HEX.accent6 } }];
  s.addTable([
    [th("Setting"), th("Default"), th("Effect")],
    [{ text: st("Record ownership across business units", "EnableOwnershipAcrossBusinessUnits") }, "Off", "Turns on the matrix model. Roles can come from any BU, and Owning BU can differ from the owner's BU."],
    [{ text: st("Always move record to owner BU", "AlwaysMoveRecordToOwnerBusinessUnit") }, "true", "When the owner changes, move the record to the new owner's BU. Set to false to keep records in place."],
    [{ text: st("Keep roles on BU change", "DoNotRemoveRolesOnChangeBusinessUnit") }, "false", "Moving a user to another BU removes roles from the old BU. Set to true to keep them."],
    [{ text: st("Recompute ownership", "RecomputeOwnershipAcrossBusinessUnits") }, "—", "Set to true if the feature was turned on during preview. Recalculates ownership so the Owning BU can be set."],
    [{ text: st("Append To · Business Unit table", "Privilege in a security role (BU level)") }, "—", "Required before a user can set or change a record's Owning Business Unit."],
  ], { x: 0.6, y: 1.85, w: 12.1, colW: [4.2, 1.2, 6.7], fontSize: 14, color: HEX.dk1, valign: "middle", rowH: [0.45, 0.8, 0.8, 0.8, 0.8, 0.8], border: { type: "solid", pt: 0.75, color: "D5DDE5" }, fill: { color: HEX.lt1 }, objectName: nm("table") });
  txt(s, "Source: Microsoft Learn: Power Platform admin › Security › Business units, Modernized business units, Column-level security, Masking rules.", 0.6, 6.5, 12.1, 0.35, { size: 12, color: C.accent6 });
  s.addNotes("Docs: learn.microsoft.com/power-platform/admin/wp-security-cds ; learn.microsoft.com/power-platform/admin/modernized-business-units-security ; learn.microsoft.com/power-platform/admin/field-level-security ; learn.microsoft.com/power-platform/admin/create-manage-masking-rules");

  // ===== 15. Summary =====
  s = pres.addSlide({ masterName: "CONTENT_DARK", sectionTitle: "Putting it together" });
  header(s, "Three things to remember", "If you only keep one slide, keep this one.");
  [["1", "Roles say what, and how far", "Privileges × access level, measured from the BU the role was assigned from."],
   ["2", "Records carry Owner + Owning BU", "Modernized BUs let the two differ, giving matrix access without sharing."],
   ["3", "Columns are the last gate", "Column security and masking narrow what record access already allows."]].forEach(([n, h, b], i) => {
    const x = 0.6 + i * 4.1;
    txt(s, n, x, 2.4, 1.2, 1.2, { size: 66, bold: true, color: C.accent2 });
    txt(s, h, x, 3.75, 3.8, 0.85, { size: 22, bold: true, color: C.background1 });
    txt(s, b, x, 4.7, 3.7, 1.3, { size: 16, color: C.background2 });
  });
  s.addNotes("Recap: roles, ownership and BUs, then column security. Use the decision-flow slide when troubleshooting access.");

  await pres.writeFile({ fileName: OUT });
  if (APPLY_THEME) { const { applyTheme } = require(APPLY_THEME); await applyTheme(OUT, THEME); }
  console.log("wrote", OUT);
})();
