# Coding Exam Tasks

Complete these tasks in order. Each task builds on the previous one.

## Prerequisites

- Read `brand.js` and `product.js` completely — these are your reference implementations
- Read `ListPageTemplate.vue` to understand how models connect to views
- Read `objects.js` to understand the model registry

---

## Task 1: Complete the Instance and Instance Group Models

**Files:** `src/api/models/instance.js`, `src/api/models/grouping/instancegroup.js`

Implement the Instance model following the exact pattern from `brand.js` and `product.js`.

**Checklist:**

- [ ] Implement `parseFieldValues(content)` — map `public_id` → `id`, `name` → `title`, `product.name` → `product_name`
- [ ] Implement `getID(id)` — parse `response.data.instance`
- [ ] Implement `getList()` — parse `response.data.instances`
- [ ] Implement `search(value, page)` — parse `response.data.instances`, return `{ maxPages, entries }`
- [ ] Implement `searchFields()` — at minimum: `{ name: null, product: 'product_single' }`
- [ ] Implement `tableHeaders()` — columns for Name, Product, Type

**How to verify:** Register in `objects.js` (Task 5), then navigate to the Instances page.

## Task 2: Design and create an artwork training tool

TrueMed has a web-based artwork training tool, that allows users to upload a PDF file and convert it into something that can be used as a collection of verification targets by TrueMed AI.

Refer to the video of pre-existing functionality for your design.

Each verification target represents a surface that we want to verify against

Your task is to design and develop a tool that recreates that functionality.

User journey:

- User selects a Product to add the new Instance Group under.
- User uploads a PDF file to be used
- An editor view opens with a preview of the PDF file
- In this editor view users can perform the following
  - Selecting regions in the artwork file to train in as verification targets
  - Automatic region selection by using the guides/profile layer in the artwork file
- Once the desired surfaces have been selected, the user can proceed to review each surface
- The user can also mask out sections that contain stickers or variable data
- Once this is done, there is one last review stage where the user can toggle on/off layers in the artwork that should be a part of the trained in final data
- Data is sent to POST /instance-group
