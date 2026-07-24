# TrueMed Interview App

A simplified Vue 2 + Vuetify web application for pharmaceutical product authentication management. This project is used as a coding exam — you will complete the unfinished parts following the patterns established by the working reference code.

## Architecture

This app mirrors the architecture of our production application:

```
src/
├── api/                    # API communication layer
│   ├── apiconf.js          # Axios instance + workspace URL
│   ├── services.js         # Universal CRUD operations (Model factory)
│   ├── objects.js          # Model registry (maps type strings to model objects)
│   ├── access/             # Role-based access control
│   ├── functions/           
│   │   └── request.js      # Error handling wrapper
│   └── models/             # Data models (one per API resource)
│       ├── brand.js        # ✅ Complete reference
│       ├── product.js      # ✅ Complete reference
│       ├── instance.js     # ❌ TODO: Implement
│       ├── scan.js         # ❌ TODO: Implement
│       └── grouping/
│           ├── instancegroup.js  # ❌ TODO: Implement
│           └── scangroup.js      # ❌ TODO: Implement
├── components/
│   ├── core/               # Reusable UI components (ActionBtn, Drawer, etc.)
│   ├── templates/          # Auto-generating templates (ListPageTemplate, DataTable)
│   ├── dialogs/            # Create/Edit/Delete dialogs
│   │   └── generic/        # Generic dialog components (auto-generate from model)
│   └── form/               # Form components (BrandPicker, ProductPicker)
├── views/                  # Page-level components (one per route)
│   ├── Brands.vue          # ✅ Complete reference
│   ├── Products.vue        # ✅ Complete reference
│   ├── Instances.vue       # ❌ TODO: Complete
│   ├── InstanceGroups.vue  # ❌ TODO: Complete
│   ├── ScanGroups.vue      # ❌ TODO: Complete
│   ├── Scans.vue           # ❌ TODO: Complete
│   └── single/
│       ├── BrandSingle.vue    # ✅ Complete reference
│       ├── ProductSingle.vue  # ✅ Complete reference
│       └── InstanceSingle.vue # ❌ TODO: Implement
├── store.js                # Vuex store (auth, user data)
├── router.js               # Vue Router (routes + auth guards)
└── main.js                 # Global component registration
```

## Key Concepts

### The Model Pattern
Each API resource is represented by a model file (e.g., `brand.js`). A model defines:
- **parseFieldValues(content)** — Normalizes API response data
- **getID(id)** — Fetches a single item
- **getList()** — Fetches all items
- **search(value, page)** — Searches with filters and pagination
- **searchFields()** — Defines filter types for the search panel
- **tableHeaders()** — Defines columns for the data table

Models are created using `new Services.Model(type, getList, getID)` which auto-provides `.create()`, `.updateID()`, `.deleteID()` methods.

### The Objects Registry
`objects.js` maps string keys to model objects. This is how `ListPageTemplate` finds the right model when you pass `type="brand"`.

### ListPageTemplate Auto-Generation
Views like `Brands.vue` are just 15 lines of code because `ListPageTemplate` auto-generates the table, filters, and pagination from the model definition.

## Setup

```bash
cd app
npm install
npm run serve
```


## Data Model Hierarchy

```
Brand
  └── Product
        ├── Instance Group (SKU)
        │     └── Instance (trained reference)
        └── Scan Group (inspection session)
              └── Scan (individual scan result)
```

## Your Tasks

See **TASKS.md** for the ordered task list with difficulty ratings.

## Tips

1. **Start with `brand.js`** — Read it thoroughly to understand the model pattern
2. **Check `objects.js`** — Every model must be registered here to work with ListPageTemplate
3. **Use `$bus.emit('refresh{type}page')`** — To refresh list views after create/edit/delete
4. **The API pluralizes** — `response.data.brand` (single) vs `response.data.brands` (list)
5. **`parseFieldValues` is critical** — It maps API field names to what components expect
