# Dataverse security: visual guide

Two companion files that explain how Microsoft Dataverse security works:

| File | What's inside |
|---|---|
| `Dataverse-Security-Explained.pptx` | A 15-slide deck with speaker notes: the five security layers, business unit hierarchy, access levels (depth), anatomy of a security role, Owner vs. Owning Business Unit, classic vs. modernized (matrix) business units, teams and member privilege inheritance, sharing and hierarchy security, column security and masking, the record-access decision flow, design recommendations, and a settings reference. |
| `Dataverse-Security-Diagrams.vsdx` | Five Visio pages: (1) BU hierarchy and access-level scopes, (2) classic vs. modernized BUs, (3) security model map, (4) record access decision flow, (5) column security and masking. |

All diagrams are native, editable shapes. The theme colors are used consistently:
teal = in scope / granted, amber = ownership, coral = denied, navy = root / organization.

## Regenerate

```bash
# PowerPoint (needs pptxgenjs, react, react-dom, react-icons, sharp)
node src/build_deck.js Dataverse-Security-Explained.pptx [path/to/apply_theme.js]

# Visio (standard-library Python only)
python3 src/build_visio.py Dataverse-Security-Diagrams.vsdx
```

The Visio connectors are drawn as lines and are not glued to shapes. If you move a shape, re-route its lines by hand, or swap them for Visio Dynamic Connectors.

## Sources (Microsoft Learn)

- Security concepts and business units: https://learn.microsoft.com/power-platform/admin/wp-security-cds
- Modernized business units: https://learn.microsoft.com/power-platform/admin/modernized-business-units-security
- Column-level security: https://learn.microsoft.com/power-platform/admin/field-level-security
- Masking rules: https://learn.microsoft.com/power-platform/admin/create-manage-masking-rules
- Hierarchy security: https://learn.microsoft.com/power-platform/admin/hierarchy-security
