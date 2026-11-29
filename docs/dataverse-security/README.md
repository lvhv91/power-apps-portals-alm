# Dataverse security: visual guide

Learning material that explains how Microsoft Dataverse security works, from first sign-in to the last column check.

| File | What's inside |
|---|---|
| `Dataverse-Security-Explained.pptx` | 37 slides with speaker notes, in six sections: **Foundations** (five layers, environment access and principal types, BU tree, access levels, role anatomy, the eight privileges and the Append pair, predefined roles) · **Ownership & BUs** (Owner vs. Owning BU, classic vs. modernized BUs, matrix example) · **Teams** (four team types, owner teams, access teams and templates, Entra group teams and membership types, Entra sync lifecycle, modernized BUs + Entra group team pattern, comparison matrix) · **Sharing, cascading & hierarchy** · **Column security** (profiles, masking, setup, field sharing) · **Putting it together** (decision flow, troubleshooting tools, Power Pages table permissions, recommendations, two settings references, summary). |
| `Dataverse-Security-Diagrams.vsdx` | 12 Visio pages, one concept each, with numbered callouts and a key takeaway: overview · BU hierarchy & access levels · role anatomy · classic vs. modernized · teams · Entra group team sync (swimlane) · reference pattern · sharing / access teams / cascading · hierarchy security · column security & masking · model map · decision flow. |

All diagrams are native, editable shapes in one colour system:
teal = in scope / granted · amber = ownership / the user · coral = denied · slate = Entra ID / roles · navy = root / organization.

## Regenerate

```bash
# PowerPoint (needs pptxgenjs, react, react-dom, react-icons, sharp)
node src/build_deck.js Dataverse-Security-Explained.pptx [path/to/apply_theme.js]

# Visio (Python 3 + Pillow; icons come from src/icons, made by src/render_icons.js)
python3 src/build_visio.py Dataverse-Security-Diagrams.vsdx
```

The Visio connectors are drawn as polylines and are not glued to shapes. If you move a shape, re-route its lines by hand, or swap them for Visio Dynamic Connectors.

## Sources (Microsoft Learn)

- Security concepts, business units, modernized BUs: https://learn.microsoft.com/power-platform/admin/wp-security-cds · https://learn.microsoft.com/power-platform/admin/modernized-business-units-security
- Security roles and predefined roles: https://learn.microsoft.com/power-platform/admin/security-roles-privileges · https://learn.microsoft.com/power-platform/admin/database-security
- Teams, access teams, Entra group teams: https://learn.microsoft.com/power-platform/admin/manage-teams · https://learn.microsoft.com/power-platform/admin/manage-group-teams · https://learn.microsoft.com/power-apps/developer/data-platform/use-access-teams-owner-teams-collaborate-share-information
- Reference architecture (Entra groups): https://learn.microsoft.com/power-platform/architecture/reference-architectures/standardize-dataverse-access-control
- Hierarchy security: https://learn.microsoft.com/power-platform/admin/hierarchy-security
- Cascading: https://learn.microsoft.com/power-apps/maker/data-platform/create-edit-entity-relationships
- Column security and masking: https://learn.microsoft.com/power-platform/admin/field-level-security · https://learn.microsoft.com/power-platform/admin/create-manage-masking-rules
- Check Access: https://learn.microsoft.com/power-apps/user/access-checker
- Power Pages table permissions: https://learn.microsoft.com/power-pages/security/table-permissions
