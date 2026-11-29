// Deep-dive slides for Dataverse-Security-Explained.pptx (used by build_deck.js).
// Each function receives K = { pres, C, HEX, I, box, txt, line, circleIcon, pill, header, nm, tbl, bullets } and adds one slide.

const SEC = {
  intro: "Introduction", found: "Foundations", own: "Ownership and business units", teams: "Teams",
  share: "Sharing, cascading and hierarchy", col: "Column security", together: "Putting it together",
};

function agenda(K) {
  const { pres, C, I, box, txt, circleIcon, header } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.intro });
  header(s, "What this guide covers", "Six sections, from first sign-in to the final column check.");
  const items = [
    ["01", "FaLayerGroup", C.accent4, "Foundations", "Environment access, BUs, access levels, roles and privileges"],
    ["02", "FaSitemap", C.accent1, "Ownership & business units", "Owner vs. Owning BU, classic vs. modernized BUs"],
    ["03", "FaUsers", C.accent5, "Teams", "Owner, access and Entra group teams, sync and patterns"],
    ["04", "FaShareAlt", C.accent2, "Sharing, cascading & hierarchy", "Record-level exceptions and manager access"],
    ["05", "FaLock", C.accent3, "Column security", "Profiles, masking and field sharing"],
    ["06", "FaCheck", C.text2, "Putting it together", "Decision flow, troubleshooting, Power Pages, settings"],
  ];
  items.forEach(([n, ic, col, t, d], i) => {
    const x = 0.6 + (i % 3) * 4.1, y = 1.9 + Math.floor(i / 3) * 2.5;
    box(s, x, y, 3.9, 2.3, { fill: C.background2, name: "agenda-tile" });
    txt(s, n, x + 0.25, y + 0.2, 1.2, 0.6, { size: 28, bold: true, color: C.accent2 });
    circleIcon(s, I[ic], x + 3.0, y + 0.2, 0.65, col);
    txt(s, t, x + 0.25, y + 0.95, 3.45, 0.45, { size: 18, bold: true, color: C.text2 });
    txt(s, d, x + 0.25, y + 1.42, 3.45, 0.8, { size: 14 });
  });
  s.addNotes("Use the section dividers to navigate. Sections 03 and 04 hold the deep dives on teams, Entra group sync, sharing, cascading and hierarchy security.");
}

function divider(K, sec, num, title, sub, ic) {
  const { pres, C, I, txt, circleIcon } = K;
  const s = pres.addSlide({ masterName: "DIVIDER", sectionTitle: sec });
  txt(s, num, 0.8, 1.45, 3, 1.3, { size: 72, bold: true, color: C.accent2 });
  s.addText(title, { placeholder: "title" });
  s.addText(sub, { placeholder: "body" });
  circleIcon(s, I[ic], 9.7, 2.3, 2.6, C.accent1);
  s.addNotes(`Section ${num}: ${title}. ${sub}`);
}

function envAccess(K) {
  const { pres, C, I, box, txt, line, circleIcon, header } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.found });
  header(s, "Who gets in: environment access", "Before any role applies, the user has to reach the environment. Five checks, in order.");
  const steps = [
    ["FaCloud", C.accent4, "Entra ID identity", "A user or guest in your tenant signs in."],
    ["FaIdBadge", C.accent6, "License", "A Power Apps or Dynamics 365 license."],
    ["FaKey", C.accent6, "Env security group", "If one is set, the user must be a member."],
    ["FaUser", C.accent1, "Dataverse user", "Created at first sign-in or by an admin, in the root BU."],
    ["FaUserShield", C.accent1, "Security role", "At least one, directly or through a team."],
  ];
  steps.forEach(([ic, col, t, d], i) => {
    const x = 0.6 + i * 2.47;
    box(s, x, 1.85, 2.25, 2.15, { fill: C.background2, name: "step" });
    circleIcon(s, I[ic], x + 0.2, 2.0, 0.6, col);
    txt(s, String(i + 1), x + 1.75, 2.0, 0.35, 0.6, { size: 22, bold: true, color: C.accent2, align: "right", valign: "middle" });
    txt(s, t, x + 0.2, 2.72, 1.95, 0.38, { size: 15, bold: true, color: C.text2 });
    txt(s, d, x + 0.2, 3.1, 1.95, 0.85, { size: 13 });
    if (i < 4) line(s, x + 2.25, 2.92, x + 2.47, 2.92, { color: C.accent6, w: 1.75 });
  });
  txt(s, "Who can be a principal", 0.6, 4.15, 6, 0.35, { size: 16, bold: true, color: C.text2 });
  [["FaUser", C.accent2, "People", "Licensed Entra users. Get roles directly or through teams."],
   ["FaCogs", C.accent4, "Application users", "An Entra app registration mapped to a Dataverse user, for integrations. Gets roles, needs no license."],
   ["FaUserFriends", C.accent5, "Guests (B2B)", "Users from other tenants. Need a license and a role like anyone else."],
   ["FaGlobe", C.accent1, "Power Pages visitors", "Contacts, not Dataverse users. Secured by web roles and table permissions."]].forEach(([ic, col, t, d], i) => {
    const x = 0.6 + i * 3.07;
    box(s, x, 4.55, 2.9, 2.2, { fill: C.background1, line: "D5DDE5", lw: 0.75, shadow: true, name: "principal" });
    circleIcon(s, I[ic], x + 0.2, 4.72, 0.55, col);
    txt(s, t, x + 0.88, 4.72, 1.9, 0.55, { size: 15, bold: true, color: C.text2, valign: "middle" });
    txt(s, d, x + 0.2, 5.4, 2.55, 1.3, { size: 13 });
  });
  s.addNotes("Tenant roles such as Power Platform administrator or Dynamics 365 administrator manage environments, but need the System Administrator security role in an environment to work with its data. If users can't sign in, check the license, the environment security group, and that a role is assigned directly or through a group team.");
}

function privileges(K) {
  const { pres, C, I, box, txt, line, pill, header } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.found });
  header(s, "The eight privileges, and the Append pair", "Each privilege answers \"may I do this to a row?\" Append and Append To always work as a pair.");
  const p = [["C", "Create", "Add new rows"], ["R", "Read", "Open and view rows"], ["W", "Write", "Change existing rows"], ["D", "Delete", "Remove rows"],
    ["A", "Append", "Attach this row to another"], ["AT", "Append To", "Let rows be attached to this one"], ["As", "Assign", "Hand ownership to someone else"], ["S", "Share", "Grant others access to a row"]];
  p.forEach(([ab, t, d], i) => {
    const x = 0.6 + (i % 2) * 3.1, y = 1.85 + Math.floor(i / 2) * 1.08;
    box(s, x, y, 2.95, 0.98, { fill: C.background2, name: "priv" });
    s.addShape(pres.shapes.OVAL, { x: x + 0.15, y: y + 0.2, w: 0.58, h: 0.58, fill: { color: i === 4 || i === 5 ? C.accent2 : C.accent4 }, line: { type: "none" }, objectName: K.nm("priv-dot") });
    txt(s, ab, x + 0.15, y + 0.2, 0.58, 0.58, { size: 13, bold: true, align: "center", valign: "middle", color: i === 4 || i === 5 ? C.text1 : C.background1 });
    txt(s, t, x + 0.88, y + 0.1, 2.0, 0.35, { size: 15, bold: true, color: C.text2 });
    txt(s, d, x + 0.88, y + 0.45, 2.0, 0.5, { size: 13 });
  });
  txt(s, "Every privilege is set per table, each with its own access level.", 0.6, 6.25, 6.1, 0.45, { size: 13, italic: true, color: C.accent6 });
  box(s, 6.95, 1.85, 5.75, 4.95, { fill: C.background2, name: "append-panel" });
  const ex = (y, title, a, aSub, b, bSub) => {
    txt(s, title, 7.2, y, 5.3, 0.35, { size: 15, bold: true, color: C.text2 });
    box(s, 7.2, y + 0.45, 2.1, 0.95, { fill: C.text2, name: "rec" });
    txt(s, [{ text: a, options: { bold: true, breakLine: true } }, { text: aSub, options: { fontSize: 11 } }], 7.2, y + 0.45, 2.1, 0.95, { size: 15, color: C.background1, align: "center", valign: "middle" });
    line(s, 9.3, y + 0.92, 10.35, y + 0.92, { color: C.accent2, w: 2.5 });
    box(s, 10.35, y + 0.45, 2.1, 0.95, { fill: C.accent1, name: "rec" });
    txt(s, [{ text: b, options: { bold: true, breakLine: true } }, { text: bSub, options: { fontSize: 11 } }], 10.35, y + 0.45, 2.1, 0.95, { size: 15, color: C.background1, align: "center", valign: "middle" });
    pill(s, "needs Append", 7.35, y + 1.5, 1.8, 0.36, C.accent2, C.text1, { size: 12 });
    pill(s, "needs Append To", 10.45, y + 1.5, 1.9, 0.36, C.accent2, C.text1, { size: 12 });
  };
  ex(1.95, "Add a note to an opportunity", "Note", "Regarding → opportunity", "Opportunity", "the row it points at");
  ex(4.05, "Set a contact's company", "Contact", "Company → account", "Account", "the row it points at");
  txt(s, "Rule of thumb: Append on the row that holds the lookup, Append To on the row it points at.", 7.2, 6.05, 5.3, 0.65, { size: 14, bold: true, color: C.accent1 });
  s.addNotes("Append and Append To are checked together whenever a lookup is set or a row is associated. The row that stores the lookup needs Append; the target row needs Append To.");
}

function predefinedRoles(K) {
  const { pres, C, txt, header, tbl } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.found });
  header(s, "Predefined security roles", "Every environment with Dataverse includes these. They can't be edited: copy one to start a custom role.");
  tbl(s, [
    ["Role", "Typically for", "What it gives"],
    ["System Administrator", "Environment admins", "Full access to data and customizations. Bypasses role and column checks."],
    ["System Customizer", "Makers building tables and apps", "Full customization rights. Sees mainly the records they create."],
    ["Environment Maker", "Makers of apps, flows, connections", "Can create resources, but has no data privileges."],
    ["Basic User", "Everyday app users", "Run apps and work with records they own in core tables."],
    ["App Opener", "Base for custom roles", "The minimum privileges needed to open an app."],
    ["Delegate", "People who act for others", "Act on behalf of another user. Combine with a role that has data access."],
    ["Service Reader", "Non-interactive services", "Read access to all tables, including custom tables."],
    ["Service Writer", "Non-interactive services", "Read and write access to all tables."],
  ], { x: 0.6, y: 1.85, w: 12.1, colW: [2.6, 3.4, 6.1], rowH: 0.5, fontSize: 14, boldFirstCol: true });
  txt(s, "Tenant admin roles (Power Platform administrator, Dynamics 365 administrator) need System Administrator in the environment to work with its data.", 0.6, 6.45, 12.1, 0.4, { size: 13, italic: true, color: C.accent6 });
  s.addNotes("Start custom roles from App Opener (minimum to run an app) or Basic User (adds core business tables). Application users get their own set of service-installed roles.");
}

function ownerTeams(K) {
  const { pres, C, I, box, txt, line, circleIcon, header } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.teams });
  header(s, "Owner teams in depth", "An owner team is a security principal. It holds roles and owns records, and members act through it.");
  box(s, 0.6, 1.85, 6.4, 4.95, { fill: C.background2, name: "diagram" });
  box(s, 2.3, 2.1, 3.0, 0.95, { fill: C.accent5, shadow: true, name: "team" });
  txt(s, [{ text: "Bid team", options: { bold: true, breakLine: true } }, { text: "Owner team · BU: Sales", options: { fontSize: 12 } }], 2.3, 2.1, 3.0, 0.95, { size: 16, color: C.background1, align: "center", valign: "middle" });
  K.pill(s, "Role: Salesperson", 5.45, 2.35, 1.4, 0.45, C.accent4, C.background1, { size: 11 });
  line(s, 5.3, 2.57, 5.45, 2.57, { arrow: false, color: C.accent4 });
  [["Ana", "Sales"], ["Ben", "Service"], ["Chloe", "Finance"]].forEach(([n, bu], i) => {
    const x = 0.85 + i * 2.05;
    line(s, 3.8, 3.05, x + 0.9, 3.55, { arrow: false, color: C.accent6, w: 1.25 });
    box(s, x, 3.55, 1.8, 0.75, { fill: C.accent2, transp: 70, name: "member" });
    txt(s, [{ text: n, options: { bold: true, breakLine: true } }, { text: "BU: " + bu, options: { fontSize: 12 } }], x, 3.55, 1.8, 0.75, { size: 14, align: "center", valign: "middle" });
  });
  txt(s, "Records owned by Bid team", 0.85, 4.6, 5.9, 0.35, { size: 14, bold: true, color: C.text2 });
  ["Opportunity A", "Opportunity B", "Account C"].forEach((r, i) => {
    const x = 0.85 + i * 2.05;
    box(s, x, 5.0, 1.8, 0.6, { fill: C.accent1, name: "record" });
    txt(s, r, x, 5.0, 1.8, 0.6, { size: 13, bold: true, color: C.background1, align: "center", valign: "middle" });
  });
  txt(s, "Members from three BUs all reach these records through the team.", 0.85, 5.8, 5.9, 0.8, { size: 13, italic: true, color: C.accent6 });
  [["FaSitemap", C.accent1, "Belongs to one BU", "Members can come from any business unit."],
   ["FaFileAlt", C.accent1, "Owns records", "Assign a record to the team. Every member gets access through the team's roles."],
   ["FaUsers", C.accent5, "Members inherit, not own", "A team role doesn't let members create their own records unless Direct User (Basic) inheritance is set."],
   ["FaRandom", C.accent2, "Cross-BU collaboration", "The classic way to share data across BUs. Modernized BUs often replace it."],
   ["FaIdBadge", C.accent5, "Consider Entra group teams", "Same capabilities, with membership managed in Entra ID."]].forEach(([ic, col, t, d], i) => {
    const y = 1.85 + i * 1.0;
    circleIcon(s, I[ic], 7.35, y + 0.1, 0.55, col);
    txt(s, t, 8.1, y + 0.02, 4.6, 0.35, { size: 15, bold: true, color: C.text2 });
    txt(s, d, 8.1, y + 0.37, 4.6, 0.6, { size: 13 });
  });
  s.addNotes("A team has full access rights on the records it owns. Team members also keep the privileges from their own roles and any other teams. Use owner teams when ownership by a group is required and the teams are known at design time.");
}

function accessTeams(K) {
  const { pres, C, I, box, txt, line, circleIcon, header, bullets } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.teams });
  header(s, "Access teams and team templates", "Access teams own nothing and hold no roles. They only receive access to specific records.");
  [["FaUserFriends", C.accent2, "User-created", "Created manually with team type Access. Share many records with it. Good when the teams aren't known at design time."],
   ["FaClipboardList", C.accent5, "System-managed", "Created per record from a template when the first member is added. Covers that one record only."]].forEach(([ic, col, t, d], i) => {
    const x = 0.6 + i * 3.15;
    box(s, x, 1.85, 3.0, 2.35, { fill: C.background1, line: "D5DDE5", lw: 0.75, shadow: true, name: "access-type" });
    circleIcon(s, I[ic], x + 0.2, 2.0, 0.55, col);
    txt(s, t, x + 0.88, 2.0, 2.0, 0.55, { size: 16, bold: true, color: C.text2, valign: "middle" });
    txt(s, d, x + 0.2, 2.68, 2.65, 1.45, { size: 13 });
  });
  box(s, 0.6, 4.4, 6.15, 2.4, { fill: C.background2, name: "rules" });
  txt(s, "Rules to know", 0.8, 4.5, 5.8, 0.35, { size: 15, bold: true, color: C.text2 });
  bullets(s, ["Members need at least User-level Read on the table, plus privileges that match the template's rights.",
    "Adding members needs the Share privilege on the record.",
    "Changing a template's rights only affects teams created afterwards.",
    "Template limits: MaxAutoCreatedAccessTeamsPerEntity, MaxEntitiesEnabledForAutoCreatedAccessTeams."], 0.8, 4.9, 5.8, 1.85, 13);
  const st = (n, y) => { K.pill(s, String(n), 7.05, y, 0.4, 0.4, C.accent5, C.background1, { size: 12 }); };
  box(s, 7.6, 1.85, 5.1, 1.05, { fill: C.accent5, transp: 80, line: C.accent5, name: "template" });
  txt(s, [{ text: "Team template · Account", options: { bold: true, breakLine: true } }, { text: "Rights: Read, Write, Share · table enabled for access teams", options: { fontSize: 12 } }], 7.8, 1.85, 4.8, 1.05, { size: 15, valign: "middle" });
  st(1, 2.17);
  line(s, 10.15, 2.9, 10.15, 3.15, { color: C.accent5, w: 1.75 });
  box(s, 7.6, 3.15, 5.1, 2.05, { fill: C.background1, line: C.accent6, lw: 0.75, name: "form" });
  box(s, 7.6, 3.15, 5.1, 0.45, { fill: C.text2, name: "form-head" });
  txt(s, "Account form · Fabrikam", 7.8, 3.15, 4.8, 0.45, { size: 13, bold: true, color: C.background1, valign: "middle" });
  txt(s, "Subgrid: Bid team members", 7.8, 3.68, 4.8, 0.3, { size: 12, bold: true, color: C.accent6 });
  ["Ana Silva", "Ben Okafor"].forEach((n, k) => { box(s, 7.8, 4.05 + k * 0.5, 4.7, 0.42, { fill: C.background2, name: "row" }); txt(s, n, 7.95, 4.05 + k * 0.5, 4.4, 0.42, { size: 13, valign: "middle" }); });
  st(2, 3.97);
  line(s, 10.15, 5.2, 10.15, 5.45, { color: C.accent5, w: 1.75 });
  box(s, 7.6, 5.45, 5.1, 0.75, { fill: C.accent5, name: "auto-team" });
  txt(s, "System-managed access team, for Fabrikam only", 7.6, 5.45, 5.1, 0.75, { size: 14, bold: true, color: C.background1, align: "center", valign: "middle" });
  st(3, 5.62);
  txt(s, "Delete the template and its teams go with it.", 7.6, 6.35, 5.1, 0.4, { size: 13, italic: true, color: C.accent6 });
  s.addNotes("Steps: enable the table for auto-created access teams, create a team template with the access rights, then add the template subgrid to the table's form. Adding the first member creates the team for that record.");
}

function entraTeams(K) {
  const { pres, C, HEX, I, box, txt, circleIcon, header, tbl } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.teams });
  header(s, "Microsoft Entra group teams", "A Dataverse team linked to an Entra group. Entra ID decides who is in it, Dataverse decides what it can do.");
  txt(s, "Team type follows the group type", 0.6, 1.85, 6, 0.35, { size: 15, bold: true, color: C.text2 });
  [["FaKey", C.accent4, "Security group team", "From an Entra security group."], ["FaUsers", C.accent5, "Microsoft 365 group team", "From a Microsoft 365 group (the one behind a Teams team)."]].forEach(([ic, col, t, d], i) => {
    const x = 0.6 + i * 3.1;
    box(s, x, 2.25, 2.95, 1.35, { fill: C.background2, name: "group-type" });
    circleIcon(s, I[ic], x + 0.15, 2.4, 0.5, col);
    txt(s, t, x + 0.75, 2.38, 2.1, 0.55, { size: 14, bold: true, color: C.text2, valign: "middle" });
    txt(s, d, x + 0.15, 2.98, 2.7, 0.6, { size: 12 });
  });
  txt(s, "Both own records and hold roles, like owner teams.", 0.6, 3.7, 6.1, 0.35, { size: 13, italic: true, color: C.accent6 });
  txt(s, "Supported group membership", 0.6, 4.15, 6, 0.35, { size: 15, bold: true, color: C.text2 });
  [["Assigned", true], ["Dynamic User", true], ["Dynamic Device", false]].forEach(([t, ok], i) => {
    const x = 0.6 + i * 2.05;
    box(s, x, 4.55, 1.9, 0.5, { fill: ok ? C.accent5 : C.accent3, r: 0.25, name: "membership" });
    txt(s, (ok ? "✓  " : "✕  ") + t, x, 4.55, 1.9, 0.5, { size: 13, bold: true, color: C.background1, align: "center", valign: "middle" });
  });
  txt(s, "Membership type decides who joins", 6.95, 1.85, 5.75, 0.35, { size: 15, bold: true, color: C.text2 });
  tbl(s, [["Membership type", "Team members are…"],
    ["Members and guests", "Member and guest users from the group's Members"],
    ["Members", "Only member users from the group's Members"],
    ["Owners", "Member users from the group's Owners"],
    ["Guests", "Only guest users from the group's Members"]],
  { x: 6.95, y: 2.3, w: 5.75, colW: [2.2, 3.55], rowH: 0.55, fontSize: 13, boldFirstCol: true });
  [["Up to four teams per group", "One per membership type, each with its own roles."],
   ["Created in PPAC or just in time", "Assigning a role or record to a group through the API creates the team."],
   ["Fixed after creation", "The group's object ID and the membership type can't be changed."]].forEach(([t, d], i) => {
    const x = 0.6 + i * 4.1;
    box(s, x, 5.35, 3.9, 1.4, { fill: C.background1, line: "D5DDE5", lw: 0.75, shadow: true, name: "fact" });
    txt(s, [{ text: t, options: { bold: true, color: C.text2, breakLine: true } }, { text: d }], x + 0.2, 5.45, 3.5, 1.25, { size: 13 });
  });
  s.addNotes("The team takes the group's name. If the environment has a security group, add the group team's Entra group to it so members can reach the environment. Shared apps can be shared with a group team so members can run them immediately.");
}

function entraSync(K) {
  const { pres, C, box, txt, line, header } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.teams });
  header(s, "Entra group team sync, step by step", "Membership changes in Entra ID take effect in Dataverse when the user next signs in.");
  const E = C.accent4, V = C.accent6, D = C.accent1;
  const steps = [[E, "Create group", "Security or Microsoft 365"], [D, "Create group team", "Pick group and membership type"],
    [D, "Assign a role", "Choose privilege inheritance"], [V, "Gate the environment", "Add group to env security group"],
    [E, "Add Ana", "Provisioning, review or by hand"], [D, "Ana signs in", "User created just in time, roles derived"],
    [E, "Remove Ana", "She leaves the group"], [D, "Next sign-in", "Removed from team, access gone"]];
  line(s, 0.85, 3.85, 12.5, 3.85, { color: "C9D3DD", w: 3, arrow: false });
  steps.forEach(([col, t, d], i) => {
    const cx = 1.5 + i * 1.5, up = i % 2 === 0;
    s.addShape(pres.shapes.OVAL, { x: cx - 0.3, y: 3.55, w: 0.6, h: 0.6, fill: { color: col }, line: { color: "FFFFFF", width: 2 }, objectName: K.nm("node") });
    txt(s, String(i + 1), cx - 0.3, 3.55, 0.6, 0.6, { size: 15, bold: true, color: C.background1, align: "center", valign: "middle" });
    const cy = up ? 1.95 : 4.45;
    line(s, cx, up ? 3.25 : 4.15, cx, up ? 3.55 : 4.45, { color: col, w: 1.25, arrow: false });
    box(s, cx - 0.9, cy, 1.8, 1.3, { fill: col, transp: 85, line: col, lw: 1, name: "step" });
    txt(s, [{ text: t, options: { bold: true, breakLine: true, color: C.text2 } }, { text: d, options: { fontSize: 12 } }], cx - 0.82, cy + 0.08, 1.64, 1.15, { size: 14, valign: "middle" });
  });
  [["Entra ID", E], ["Environment", V], ["Dataverse", D]].forEach(([t, col], i) => K.pill(s, t, 0.6 + i * 1.6, 6.15, 1.45, 0.4, col, C.background1, { size: 12 }));
  box(s, 5.55, 5.95, 7.15, 0.85, { fill: C.background1, line: C.accent2, dash: "dash", lw: 1.25, name: "optional" });
  txt(s, [{ text: "Optional: ", options: { bold: true, color: C.text2 } }, { text: "a scheduled cloud flow calls SyncGroupMembersToTeam to refresh members without waiting for sign-in. Only users already in Dataverse sync." }], 5.75, 5.95, 6.85, 0.85, { size: 13, valign: "middle" });
  s.addNotes("At run time Dataverse combines roles assigned directly to the user, roles from Entra group teams, roles from owner teams, and the BU rules. Removing a user from the group removes access granted only through that team the next time they authenticate.");
}

function refPattern(K) {
  const { pres, C, I, box, txt, line, circleIcon, header, pill } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.teams });
  header(s, "Reference pattern: modernized BUs + Entra group teams", "Users stay in the root BU. Entra group membership decides which BUs' data they reach.");
  [["Users", 0.6, 1.7], ["Entra groups", 2.85, 2.45], ["Group teams (root BU) + role", 5.85, 3.25], ["Business units", 9.6, 3.1]].forEach(([t, x, w]) => txt(s, t, x, 1.8, w, 0.35, { size: 13, bold: true, color: C.text2 }));
  const ys = [2.25, 3.35, 4.45];
  ["Ana", "Ben", "Chloe"].forEach((n, i) => {
    box(s, 0.6, ys[i], 1.7, 0.8, { fill: C.accent2, transp: 70, name: "user" });
    circleIcon(s, I.FaUser, 0.7, ys[i] + 0.15, 0.5, C.accent2);
    txt(s, n, 1.3, ys[i], 0.95, 0.8, { size: 14, bold: true, valign: "middle" });
  });
  ["SG-Sales-EMEA", "SG-Service", "SG-Finance"].forEach((n, i) => {
    box(s, 2.85, ys[i], 2.45, 0.8, { fill: C.accent4, name: "group" });
    circleIcon(s, I.FaCloud, 2.95, ys[i] + 0.15, 0.5, C.text2);
    txt(s, n, 3.55, ys[i], 1.7, 0.8, { size: 13, bold: true, color: C.background1, valign: "middle" });
  });
  [["Sales EMEA team", "Salesperson · from Sales EMEA"], ["Service team", "Service Rep · from Service"], ["Finance team", "Finance User · from Finance"]].forEach(([n, r], i) => {
    box(s, 5.85, ys[i], 3.25, 0.8, { fill: C.background1, line: "D5DDE5", lw: 0.75, shadow: true, name: "team" });
    txt(s, n, 6.0, ys[i] + 0.04, 3.0, 0.35, { size: 13, bold: true, color: C.text2 });
    pill(s, r, 6.0, ys[i] + 0.42, 2.95, 0.3, C.accent2, C.text1, { size: 11 });
  });
  ["Sales EMEA", "Service", "Finance"].forEach((n, i) => {
    box(s, 9.6, ys[i], 3.1, 0.8, { fill: C.accent1, transp: 82, line: C.accent1, name: "bu" });
    txt(s, n + " BU", 9.75, ys[i], 1.5, 0.8, { size: 13, bold: true, color: C.text2, valign: "middle" });
    pill(s, "records", 11.35, ys[i] + 0.22, 1.2, 0.36, C.accent1, C.background1, { size: 11 });
  });
  const A = { color: C.accent2, w: 2 };
  line(s, 2.3, ys[0] + 0.4, 2.85, ys[0] + 0.4, A);
  line(s, 2.3, ys[0] + 0.6, 2.85, ys[1] + 0.3, A);
  line(s, 2.3, ys[1] + 0.5, 2.85, ys[1] + 0.5, A);
  line(s, 2.3, ys[2] + 0.4, 2.85, ys[2] + 0.4, A);
  ys.forEach((y) => { line(s, 5.3, y + 0.4, 5.85, y + 0.4, { color: C.accent5, w: 2 }); line(s, 9.1, y + 0.4, 9.6, y + 0.4, { color: C.accent2, w: 1.75, dash: "dash" }); });
  txt(s, "Ana is in two groups, so she reaches two BUs.", 0.6, 5.3, 4.7, 0.35, { size: 12, italic: true, color: C.accent6 });
  [["Create an Entra security group per BU"], ["Create a Dataverse group team per group"], ["Assign the BU's role to each team"], ["Add users. Several groups = matrix access"]].forEach(([t], i) => {
    const x = 0.6 + i * 3.05;
    box(s, x, 5.75, 2.95, 1.0, { fill: C.background2, name: "step" });
    pill(s, String(i + 1), x + 0.15, 6.05, 0.42, 0.42, C.accent1, C.background1, { size: 13 });
    txt(s, t, x + 0.7, 5.75, 2.15, 1.0, { size: 13, bold: true, color: C.text2, valign: "middle" });
  });
  s.addNotes("This is Microsoft's recommended way to run modernized business units at scale. Users and group teams can stay in the root BU; the security role assigned to each team comes from the BU whose data it should reach. Keep a role from the user's own BU (e.g. Basic User) for user settings.");
}

function teamCompare(K) {
  const { pres, C, header, tbl } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.teams });
  header(s, "Which team when? Side-by-side comparison", "Pick the lightest team type that meets the need.");
  tbl(s, [
    ["", "Default BU team", "Owner team", "Access team (user-created)", "Access team (system-managed)", "Entra group team"],
    ["Owns records", "Yes", "Yes", "No", "No", "Yes"],
    ["Security roles", "Yes", "Yes", "No", "No", "Yes"],
    ["Membership managed", "Automatically: all BU users", "Manually in Dataverse", "Manually in Dataverse", "Per record, via template subgrid", "In Microsoft Entra ID"],
    ["Records it reaches", "Owned by or shared with it, plus role scope", "Owned by or shared with it, plus role scope", "Records shared with it", "One record", "Owned by or shared with it, plus role scope"],
    ["Best for", "A quick BU-wide role", "Group ownership, queues", "Ad-hoc sharing to a set of people", "Per-record deal or case teams", "Governed, scalable role assignment"],
  ], { x: 0.6, y: 1.85, w: 12.1, colW: [2.1, 2.0, 2.0, 2.0, 2.0, 2.0], rowH: [0.6, 0.55, 0.55, 0.95, 1.15, 0.95], fontSize: 13, boldFirstCol: true, yesNo: true });
  s.addNotes("Access teams give access only to records shared with them; they never grant privileges. Owner and Entra group teams grant privileges through their roles and can own records.");
}

function sharing(K) {
  const { pres, C, I, box, txt, line, circleIcon, header, pill } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.share });
  header(s, "Sharing: record-level exceptions", "Sharing gives a user or team specific rights on one record, on top of their roles.");
  box(s, 0.6, 2.35, 2.5, 1.0, { fill: C.text2, shadow: true, name: "record" });
  txt(s, [{ text: "Opportunity #1042", options: { bold: true, breakLine: true } }, { text: "Owner: Ana", options: { fontSize: 12 } }], 0.6, 2.35, 2.5, 1.0, { size: 15, color: C.background1, align: "center", valign: "middle" });
  box(s, 3.9, 1.9, 2.4, 0.6, { fill: C.accent2, transp: 70, name: "user" }); txt(s, "Ben (user)", 3.9, 1.9, 2.4, 0.6, { size: 14, bold: true, align: "center", valign: "middle" });
  box(s, 3.9, 3.2, 2.4, 0.6, { fill: C.accent2, transp: 70, name: "team" }); txt(s, "Bid team (access team)", 3.9, 3.2, 2.4, 0.6, { size: 14, bold: true, align: "center", valign: "middle" });
  line(s, 3.1, 2.7, 3.9, 2.2, { color: C.accent2, w: 2 }); line(s, 3.1, 3.0, 3.9, 3.5, { color: C.accent2, w: 2 });
  txt(s, "Read · Write", 3.9, 2.52, 2.4, 0.3, { size: 12, color: C.accent6, align: "center" });
  txt(s, "Read · Append", 3.9, 3.82, 2.4, 0.3, { size: 12, color: C.accent6, align: "center" });
  txt(s, "Rights you can share", 0.6, 4.35, 5.8, 0.35, { size: 15, bold: true, color: C.text2 });
  ["Read", "Write", "Delete", "Append", "Assign", "Share"].forEach((r, i) => pill(s, r, 0.6 + (i % 3) * 1.95, 4.8 + Math.floor(i / 3) * 0.5, 1.8, 0.4, C.accent2, C.text1, { size: 13, transp: 55 }));
  box(s, 0.6, 5.95, 5.7, 0.8, { fill: C.accent1, transp: 85, name: "tip" });
  txt(s, [{ text: "Tip: ", options: { bold: true } }, { text: "Check Access on a record shows each user's access and why: direct role, team role, shared or hierarchy." }], 0.8, 5.95, 5.4, 0.8, { size: 13, valign: "middle" });
  box(s, 6.85, 1.85, 5.85, 4.9, { fill: C.text2, name: "rules" });
  txt(s, "Rules of sharing", 7.1, 2.0, 5.4, 0.45, { size: 18, bold: true, color: C.accent2 });
  [["You can only share what you have", "Needs the Share privilege. You can't grant rights you don't hold."],
   ["Recipients still need privileges", "A share opens the record, but the recipient needs the privilege in a role (at least User level)."],
   ["Prefer teams", "Share with a team instead of many users. Membership changes then update access."],
   ["Watch the cost", "Shares live in PrincipalObjectAccess. Very large numbers slow queries."],
   ["Cascading multiplies shares", "Sharing a parent can share its children too (next slide)."]].forEach(([t, d], i) => {
    const y = 2.55 + i * 0.83;
    txt(s, [{ text: t, options: { bold: true, breakLine: true } }, { text: d, options: { color: "DDE6EE" } }], 7.1, y, 5.4, 0.8, { size: 13, color: C.background1 });
  });
  s.addNotes("Sharing grants per-record access to a user or team. It is ideal for exceptions; use BUs, teams and roles for the norm.");
}

function cascading(K) {
  const { pres, C, box, txt, line, header, tbl } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.share });
  header(s, "Cascading: actions that ripple to related records", "Relationship behavior decides whether Assign, Share, Unshare and Reparent also apply to child records.");
  box(s, 2.0, 1.95, 2.4, 0.75, { fill: C.text2, shadow: true, name: "parent" });
  txt(s, [{ text: "Account", options: { bold: true, breakLine: true } }, { text: "parent", options: { fontSize: 11 } }], 2.0, 1.95, 2.4, 0.75, { size: 15, color: C.background1, align: "center", valign: "middle" });
  line(s, 3.2, 2.7, 3.2, 3.0, { arrow: false }); line(s, 1.4, 3.0, 5.0, 3.0, { arrow: false });
  ["Contacts", "Opportunities", "Tasks"].forEach((n, i) => {
    const x = 0.6 + i * 1.8;
    line(s, x + 0.8, 3.0, x + 0.8, 3.3);
    box(s, x, 3.3, 1.6, 0.6, { fill: C.accent4, transp: 75, line: C.accent4, name: "child" });
    txt(s, n, x, 3.3, 1.6, 0.6, { size: 13, bold: true, color: C.text2, align: "center", valign: "middle" });
  });
  box(s, 0.6, 4.2, 5.4, 1.55, { fill: C.background2, name: "example" });
  txt(s, [{ text: "Example: ", options: { bold: true, color: C.text2 } }, { text: "assign Fabrikam to Ben with Cascade All, and its contacts, opportunities and tasks move to Ben too. With Cascade User-owned, only the children Ana owned move." }], 0.8, 4.25, 5.0, 1.45, { size: 14, valign: "middle" });
  box(s, 0.6, 5.95, 5.4, 0.8, { fill: C.accent2, transp: 80, name: "cleanup" });
  txt(s, "Switching Share or Reparent to Cascade None runs an inherited-access cleanup job.", 0.8, 5.95, 5.0, 0.8, { size: 13, valign: "middle" });
  tbl(s, [["Behavior", "What happens to related rows"], ["Cascade All", "The action applies to every related row"], ["Cascade Active", "Only to active related rows"],
    ["Cascade User-owned", "Only to rows owned by the same user"], ["Cascade None", "Nothing cascades"]],
  { x: 6.45, y: 1.85, w: 6.25, colW: [2.2, 4.05], rowH: 0.48, fontSize: 13, boldFirstCol: true });
  [["Parental", "Every action cascades (Cascade All)."], ["Referential", "Nothing cascades. Delete only removes the link."], ["Restrict delete", "Like referential, but blocks deleting a parent that has children."]].forEach(([t, d], i) => {
    const x = 6.45 + i * 2.12;
    box(s, x, 4.45, 2.0, 1.6, { fill: C.background1, line: "D5DDE5", lw: 0.75, shadow: true, name: "type" });
    txt(s, [{ text: t, options: { bold: true, color: C.text2, breakLine: true } }, { text: d }], x + 0.15, 4.52, 1.75, 1.48, { size: 13 });
  });
  txt(s, "A table can have only one parental relationship.", 6.45, 6.25, 6.25, 0.4, { size: 13, italic: true, color: C.accent6 });
  s.addNotes("Relationship behaviors: Parental, Referential, Referential Restrict Delete, or Configurable Cascading per action (Assign, Share, Unshare, Reparent, Delete, Merge).");
}

function hierarchy(K) {
  const { pres, C, I, box, txt, line, circleIcon, header, bullets } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.share });
  header(s, "Hierarchy security: manager vs. position", "Managers reach their reports' records on top of their roles. Pick one model per environment.");
  const panel = (px, title, ic, nodes, edges, legend, facts) => {
    box(s, px, 1.85, 5.95, 4.95, { fill: C.background2, name: "panel" });
    circleIcon(s, I[ic], px + 0.2, 1.98, 0.5, C.accent4);
    txt(s, title, px + 0.85, 1.98, 4.9, 0.5, { size: 17, bold: true, color: C.text2, valign: "middle" });
    edges.forEach(([a, b, kind]) => {
      const A = nodes[a], B = nodes[b];
      line(s, px + A[1] + 0.8, A[2] + 0.45, px + B[1] + 0.8, B[2], { color: kind === "rw" ? C.accent1 : kind === "ro" ? C.accent4 : "B8C2CC", w: kind === "rw" ? 2 : 1.5, dash: kind === "ro" ? "dash" : undefined, arrow: kind !== "none" });
    });
    Object.values(nodes).forEach(([lab, nx, ny, st]) => {
      const fill = { me: C.text2, rw: C.accent1, ro: C.background1, none: C.background1 }[st];
      box(s, px + nx, ny, 1.6, 0.45, { fill, line: st === "ro" ? C.accent4 : st === "none" ? "B8C2CC" : undefined, dash: st === "ro" ? "dash" : undefined, name: "node" });
      txt(s, lab, px + nx, ny, 1.6, 0.45, { size: 12, bold: true, align: "center", valign: "middle", color: st === "me" || st === "rw" ? C.background1 : st === "none" ? C.accent6 : C.text2 });
    });
    legend.forEach(([t, col], k) => K.pill(s, t, px + 0.25 + k * 2.75, 4.6, 2.6, 0.32, col, C.background1, { size: 11 }));
    bullets(s, facts, px + 0.25, 5.05, 5.5, 1.7, 13);
  };
  panel(0.6, "Manager hierarchy", "FaUserTie",
    { ceo: ["CEO (you)", 2.17, 2.55, "me"], a: ["VP Sales", 0.55, 3.25, "rw"], b: ["VP Service", 3.8, 3.25, "rw"], c: ["Sales rep", 0.55, 3.95, "ro"], d: ["Support rep", 3.8, 3.95, "ro"] },
    [["ceo", "a", "rw"], ["ceo", "b", "rw"], ["a", "c", "ro"], ["b", "d", "ro"]],
    [["direct: read & write", C.accent1], ["deeper: read-only", C.accent4]],
    ["Based on each user's Manager field.", "Depth limits how many levels of read-only access reach down.",
      "Manager must be in the same or parent BU, unless ManagersMustBeInSameOrParentBusinessUnitAsReports = false."]);
  panel(6.75, "Position hierarchy", "FaProjectDiagram",
    { ceo: ["CEO pos.", 2.17, 2.55, "none"], a: ["VP Sales (you)", 0.55, 3.25, "me"], b: ["VP Service pos.", 3.8, 3.25, "none"], c: ["Sales Mgr pos.", 0.55, 3.95, "rw"], d: ["Service Mgr pos.", 3.8, 3.95, "none"] },
    [["ceo", "a", "none"], ["ceo", "b", "none"], ["a", "c", "rw"], ["b", "d", "none"]],
    [["direct: read & write", C.accent1], ["other branch: no access", C.accent6]],
    ["Admins define positions; each user is tagged with one.", "Works across business units.", "Only the direct ancestor path. Other branches stay hidden."]);
  s.addNotes("Direct managers or positions get Read, Write, Append and Append To on their reports' records; higher levels get read-only within Depth. Managers still need at least User-level Read on the table. Keep 50 or fewer effective users under a manager or position, and exclude tables that don't need hierarchy security.");
}

function columnSetup(K) {
  const { pres, C, I, box, txt, circleIcon, header } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.col });
  header(s, "Setting up column security and masking", "Five steps to secure a column, then decide how values can be revealed.");
  const steps = [["Enable on the column", "Power Apps › table › column › Advanced", C.accent1], ["Add a masking rule", "Optional; managed environments", C.accent2],
    ["Create a profile", "PPAC › Users + permissions", C.accent4], ["Set the permissions", "Read · Read unmasked · Create · Update", C.accent5], ["Add users or teams", "Teams scale better than users", C.text2]];
  steps.forEach(([t, d, col], i) => {
    const x = 0.6 + i * 2.43;
    s.addShape(pres.shapes.CHEVRON, { x, y: 1.95, w: 2.55, h: 1.15, fill: { color: col }, line: { type: "none" }, objectName: K.nm("chevron") });
    txt(s, [{ text: String(i + 1) + "  ", options: { fontSize: 20 } }, { text: t }], x + 0.68, 1.95, 1.6, 1.15, { size: 14, bold: true, color: col === C.accent2 ? C.text1 : C.background1, valign: "middle" });
    txt(s, d, x + 0.25, 3.2, 2.1, 0.65, { size: 12, color: C.accent6, align: "center" });
  });
  [["FaMask", C.accent2, "Read unmasked options", "Not allowed: masked only. One record: reveal one row at a time (eye icon on forms). All records: bulk unmasked reads. Keep this for back-end services."],
   ["FaCogs", C.accent4, "Reading unmasked in code", "Web API and SDK: the UnMaskedData optional parameter. Canvas apps: Dataverse.Unmask(Record, Column). Reveal requests are audited."],
   ["FaShareAlt", C.accent1, "Field sharing", "Share a secured column on a single record with a user or team, without changing any profile."]].forEach(([ic, col, t, d], i) => {
    const x = 0.6 + i * 4.1;
    box(s, x, 4.1, 3.9, 2.65, { fill: C.background1, line: "D5DDE5", lw: 0.75, shadow: true, name: "card" });
    circleIcon(s, I[ic], x + 0.2, 4.28, 0.55, col);
    txt(s, t, x + 0.9, 4.28, 2.85, 0.55, { size: 15, bold: true, color: C.text2, valign: "middle" });
    txt(s, d, x + 0.2, 4.98, 3.5, 1.7, { size: 13 });
  });
  s.addNotes("Unless a profile grants access, only system administrators can see a secured column. A secured column doesn't need a masking rule; with no rule, unauthorized users see a lock and asterisks.");
}

function troubleshooting(K) {
  const { pres, C, I, box, txt, circleIcon, header, tbl } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.together });
  header(s, "Troubleshooting access", "Built-in tools explain why someone can or can't see a record or an app.");
  [["FaSearch", C.accent1, "Check Access", "On any record: a user's privileges and why (direct role, team role, shared, hierarchy)."],
   ["FaUsers", C.accent5, "Who has access", "Lists everyone with access. Turn on IsAccessCheckerAllUsersEnabled."],
   ["FaEye", C.accent4, "App access checker", "Explains why an app is or isn't visible: license and security role."],
   ["FaCogs", C.text2, "RetrieveAccessOrigin", "API that returns a sentence explaining a user's access to a record."]].forEach(([ic, col, t, d], i) => {
    const x = 0.6 + i * 3.07;
    box(s, x, 1.85, 2.9, 2.1, { fill: C.background2, name: "tool" });
    circleIcon(s, I[ic], x + 0.2, 2.0, 0.55, col);
    txt(s, t, x + 0.88, 2.0, 1.95, 0.55, { size: 15, bold: true, color: C.text2, valign: "middle" });
    txt(s, d, x + 0.2, 2.68, 2.55, 1.2, { size: 13 });
  });
  tbl(s, [["Symptom", "Likely cause", "Where to look"],
    ["\"No security role\" at sign-in", "No role directly or via a group team, or not in the environment security group", "User roles, group teams, env group"],
    ["App doesn't appear", "Missing license, or app not shared with any of the user's roles", "App access checker"],
    ["App opens, record doesn't", "Role depth doesn't reach the record's Owning BU, or wrong BU on the role", "Check Access on the record"],
    ["Field shows ********", "No column security profile grants Read on that column", "Column security profiles"]],
  { x: 0.6, y: 4.15, w: 12.1, colW: [3.0, 5.6, 3.5], rowH: 0.52, fontSize: 13, boldFirstCol: true });
  s.addNotes("Remember the order of the decision flow: role and depth first, then sharing and hierarchy, then column security. Audit security role changes to see who changed what.");
}

function powerPages(K) {
  const { pres, C, I, box, txt, line, circleIcon, header, bullets } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.together });
  header(s, "Related: securing Power Pages visitors", "Site visitors are contacts, not Dataverse users. Web roles and table permissions secure them.");
  [["FaUser", C.accent2, "Contact", "the signed-in visitor"], ["FaIdBadge", C.accent4, "Web roles", "Anonymous, Authenticated, custom"],
   ["FaKey", C.accent5, "Table permissions", "access type + privileges"], ["FaDatabase", C.accent1, "Dataverse rows", "only what the permission allows"]].forEach(([ic, col, t, d], i) => {
    const x = 0.6 + i * 3.1;
    box(s, x, 1.9, 2.75, 1.15, { fill: C.background1, line: "D5DDE5", lw: 0.75, shadow: true, name: "pp-node" });
    circleIcon(s, I[ic], x + 0.15, 2.2, 0.55, col);
    txt(s, [{ text: t, options: { bold: true, color: C.text2, breakLine: true } }, { text: d, options: { fontSize: 12 } }], x + 0.82, 1.9, 1.85, 1.15, { size: 15, valign: "middle" });
    if (i < 3) line(s, x + 2.75, 2.47, x + 3.1, 2.47, { color: C.accent6, w: 1.75 });
  });
  [["Global", "All rows of the table. Avoid for sensitive data."], ["Contact", "Rows related to the signed-in contact."], ["Account", "Rows related to the contact's account."],
   ["Self", "Only the visitor's own contact row."], ["Parent", "Child permission: rows related to a row the parent permission grants."], ["Custom", "A FetchXML filter (enhanced authorization)."]].forEach(([t, d], i) => {
    const x = 0.6 + (i % 3) * 2.55, y = 3.4 + Math.floor(i / 3) * 1.7;
    box(s, x, y, 2.43, 1.55, { fill: C.background2, name: "access-type" });
    txt(s, [{ text: t, options: { bold: true, color: C.text2, breakLine: true, fontSize: 15 } }, { text: d }], x + 0.15, y + 0.1, 2.15, 1.38, { size: 13 });
  });
  box(s, 8.4, 3.4, 4.3, 3.25, { fill: C.text2, name: "also" });
  txt(s, "Also remember", 8.6, 3.5, 3.9, 0.4, { size: 16, bold: true, color: C.accent2 });
  bullets(s, ["Page permissions control which pages a web role can open.", "Privileges: Create, Read, Write, Delete, Append, Append To.",
    "Web API: enable per table and list the allowed columns.", "Anonymous Users applies to everyone who isn't signed in."], 8.6, 3.95, 3.95, 2.65, 13, C.background1);
  s.addNotes("Relevant to this repository: Power Pages sites (formerly Power Apps portals) secure Dataverse data with table permissions tied to web roles, not with Dataverse security roles. Prefer relationship-based access types over Global for business data.");
}

function settings2(K) {
  const { pres, C, HEX, txt, header } = K;
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: SEC.together });
  header(s, "Settings reference: teams, hierarchy and troubleshooting", "Table properties and environment database settings (Organization Settings editor) used in this guide.");
  const th = (t) => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } });
  const st = (a, b) => [{ text: a, options: { bold: true, breakLine: true } }, { text: b, options: { fontSize: 11, color: HEX.accent6 } }];
  s.addTable([
    [th("Setting"), th("Default"), th("Effect")],
    [{ text: st("Access teams on a table", "AutoCreateAccessTeams (table property)") }, "Off", "Turns on system-managed access teams for the table."],
    [{ text: st("Access team template limits", "MaxAutoCreatedAccessTeamsPerEntity · MaxEntitiesEnabledForAutoCreatedAccessTeams") }, "—", "Caps templates per table, and the number of tables enabled for them."],
    [{ text: st("Manager BU restriction", "ManagersMustBeInSameOrParentBusinessUnitAsReports") }, "true", "Manager hierarchy needs the manager in the same or a parent BU. Set to false with modernized BUs."],
    [{ text: st("Disabled reports in hierarchy", "AuthorizationEnableHSMForDisabledUsers") }, "—", "Include records owned by disabled direct reports in managers' access."],
    [{ text: st("Who has access", "IsAccessCheckerAllUsersEnabled · IsAccessCheckerNonAdminAllUsersEnabled") }, "false", "Lets admins (or also owners and users with access) see everyone who has access to a row."],
  ], { x: 0.6, y: 1.85, w: 12.1, colW: [5.0, 1.1, 6.0], fontSize: 14, color: HEX.dk1, valign: "middle", rowH: [0.45, 0.8, 0.8, 0.8, 0.8, 0.8], border: { type: "solid", pt: 0.75, color: "D5DDE5" }, fill: { color: HEX.lt1 }, objectName: K.nm("table") });
  txt(s, "Defaults marked — depend on the environment. Check current values with the Organization Settings editor before changing them.", 0.6, 6.4, 12.1, 0.35, { size: 12, color: C.accent6 });
  s.addNotes("Change environment database settings with the OrganizationSettingsEditor managed solution. Test changes in a non-production environment first.");
}

module.exports = { SEC, agenda, divider, envAccess, privileges, predefinedRoles, ownerTeams, accessTeams, entraTeams, entraSync, refPattern, teamCompare, sharing, cascading, hierarchy, columnSetup, troubleshooting, powerPages, settings2 };
