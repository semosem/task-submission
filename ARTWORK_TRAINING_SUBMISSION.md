## Product And UX Decisions

- The canvas remains the primary workspace because accurate region selection is asummed to be the core task.
- A short stepper communicates progress.
- Related tools and panels show only the controls needed for the current stage.
- Automatic detection is created as an editable selection initially.
- Manual mouth movement/resizing let users correct "detected" selections.
- Masks are attached to their verification surface.
- Regions use PDF coordinates, so selections remain stable while zooming in/out.
- DEV: User-facing Task 2 related translations is grouped in `src/locales/en.json`.

## Implementation

- `ArtworkTraining.vue` owns step state, validation, review progress, and submission.
- `ArtworkPdfWorkspace.vue` owns PDF.js rendering and canvas interactions.
- `pdfLoader.js` owns source-file reading, PDF.js setup, preview URL creation, and PDF document loading.
- `EditableArtworkRegion.vue` renders and edits both verification surfaces and masks.
- `artworkGeometry.mjs` contains pure rectangle rules.
- `artworkSurfaceDetection.js` provides the initial detection suggestion.
- Smaller components own the stepper, draggable panels, surface list, and editable regions.

## Demo | From with in the App :)

1. Open **Instance Groups** and select **Train Artwork**, or start from a Product page.
2. Select a product, enter a instance-group name, then browse or drag and drop a PDF file.
3. Use **Detect** for an initial region suggestion.
4. Select **Draw surface**, drag over a stable region, then assign role names its Front, Back, Side, Braille, or custom.
5. Mark each selected surface as reviewed.
6. Draw masks over variable data such as expiry or other information.
7. Confirm the surfaces, masks, and artwork content.
8. Select **Create** to send the result to `POST /instance-group`.

## Files Changed

### Artwork Training

- `front_app/app/src/views/ArtworkTraining.vue` adds the five-step artwork-training page and owns its state, validation, navigation, and submission.
- `front_app/app/src/components/artwork-training/SetupPanel.vue` contains product, instance-group name, and PDF inputs and  draggable.
- `front_app/app/src/components/artwork-training/StepPanel.vue` presents the controls for the active editor step.
- `front_app/app/src/components/artwork-training/ArtworkTrainingStepper.vue` displays progress through setup, surfaces, review, masks, and confirmation.
- `front_app/app/src/components/artwork-training/ArtworkPdfWorkspace.vue` renders the PDF and coordinates drawing, selection, zooming, and panning.
- `front_app/app/src/components/artwork-training/EditableArtworkRegion.vue` provides editable verification-surface and mask rectangles.
- `front_app/app/src/components/artwork-training/VerificationSurfaceList.vue` displays surfaces and their review state.
- `front_app/app/src/components/artwork-training/DraggablePanel.vue` keeps editor panels movable without coupling drag behaviour to their content.
- `front_app/app/src/services/pdfLoader.js` loads PDF.js, reads source files, creates preview URLs, and opens PDF documents independently of the page component.
- `front_app/app/src/utils/artworkGeometry.mjs` contains normalized coordinate, movement, and resizing calculations.
- `front_app/app/src/utils/artworkSurfaceDetection.js` provides the editable initial surface suggestion.

### Application Integration

- `front_app/app/src/router.js` registers the artwork-training route.
- `front_app/app/src/views/InstanceGroups.vue` adds the entry point from the Instance Groups page.
- `front_app/app/src/views/single/ProductSingle.vue` adds the product specific training entry point.
- `front_app/app/src/api/models/grouping/instancegroup.js` sends the completed training payload to the supplied Instance Group endpoint.
- `front_app/app/src/locales/en.json` contains the artwork-training interface copy.

### Documentation

- `front_app/app/package.json` only adds the focused test command.
- `README.md` links to these submission notes and verification commands.
- `ARTWORK_TRAINING_SUBMISSION.md` documents the demo, decisions, implementation, QA, and intentional limitations.

## QA

Run focused geometry tests:

```bash
cd front_app/app
npm test
```

- `front_app/app/tests/unit/artworkGeometry.test.mjs` this tries to cover the extracted geometry calculations tests.

Manual checks successfully completed:

- PDF upload and preview.
- Surface drawing, movement, eight-point resizing, and deletion.
- Zoom stability and panning at increased zoom.
- Surface-by-surface review and completion tracking.
- Mask drawing, movement, resizing, constraint, and deletion.
- Final content selection and validation.
- Successful Instance Group creation through the supplied backend.


## Scope and Future Improvements

- Automatic detection is a lightweight rendered-page and uses simple visual rules. It does not yet parse genuine PDF layers or perform OpenCV stuff.
- Final content-layer choices are submitted as metadata; it saves the user’s selections as configuration data, but it does not connect those selections to genuine PDF OPs or layers inside PDF.
- The supplied backend accepts the training payload but persists only fields represented by its current Instance Group model.
