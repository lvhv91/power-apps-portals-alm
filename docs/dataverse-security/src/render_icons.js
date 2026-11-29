// Renders the white icons used by build_visio.py into ./icons (run once; PNGs are committed).
// Requires: react, react-dom, react-icons, sharp
const React = require("react"), RDS = require("react-dom/server"), sharp = require("sharp"), fa = require("react-icons/fa");
const path = require("path");
const NAMES = ["FaSignInAlt","FaUserShield","FaSitemap","FaUsers","FaLock","FaShareAlt","FaUserTie","FaUser","FaUserFriends","FaIdBadge",
  "FaBuilding","FaKey","FaRandom","FaCloud","FaSyncAlt","FaFileAlt","FaMask","FaProjectDiagram","FaCheck","FaTimes","FaLightbulb",
  "FaLayerGroup","FaDatabase","FaClipboardList","FaEye","FaEyeSlash","FaStream","FaCogs","FaSearch","FaCodeBranch"];
(async () => {
  for (const n of NAMES) {
    const svg = RDS.renderToStaticMarkup(React.createElement(fa[n], { color: "#FFFFFF", size: 256 }));
    await sharp(Buffer.from(svg)).resize(128, 128).png().toFile(path.join(__dirname, "icons", n + ".png"));
  }
  console.log("icons:", NAMES.length);
})();
