# Adding holes to models in PreForm

URL: https://formlabs.com/global/support/Adding-holes-to-models-in-PreForm/
Descripción SEO: Add drainage holes to your model to allow air and material to escape. Starting with PreForm 3.41.0, you can add holes to your models in PreForm.
Tipo: support
Consultado: 2026-12-03


On SLA printers, a fully enclosed cavity traps air and resin during the printing process. The resulting [suction cup](/global/support/Preventing-suction-cups-in-PreForm/) may damage the resin tank or cause print failures. On SLS printers, cavities do not necessarily cause print failures but can still trap powder that could otherwise be reused. Add drainage holes to your model to allow air and material to escape.
Starting with [PreForm 3.41.0](/global/support/PreForm-Release-Notes/), you can add holes to your models in PreForm.

> [Warning] **Tip:**
> 
> - Starting with PreForm 3.65.0, model edits such as labels, drilled holes, textures, and hollowing operations now appear as individual, named entries in the model list. You can select, adjust, or delete each edit directly rather than having it baked permanently into the mesh. Reordering model edits also changes the order in which they are applied.
> 
> - [Enable the **Show Cups** toggle](/global/support/Preventing-suction-cups-in-PreForm/) to highlight potential cups in your model.
> 
> - Check the design specifications for 3D models for your printer to find requirements for minimum hole diameter and minimum drain hole diameter.

### Adding a hole to a model

To add holes to your models with the **Hole** tool:

- Click **Hole** on the toolbar to the left of the 3D scene. The **Drill Hole** panel appears.

[IMG] https://formlabs-media.formlabs.com/filer_public/a2/cf/a2cf1077-0a03-42a1-b097-352a520d2fd5/drill-cup-2-pf-3-41.jpg (alt: Preparing to drill a hole in a model with PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/a2/cf/a2cf1077-0a03-42a1-b097-352a520d2fd5/drill-cup-2-pf-3-41.jpg (alt: Preparing to drill a hole in a model with PreForm)

- Select the parameters for the hole:

| Diameter | Sets the diameter of the drilled hole. |
| --- | --- |
| Depth Mode | Set to **Automatic** to have PreForm automatically drill through to the next face. / Set to **Explicit** to set the hole depth manually. |
| Depth | If **Depth Mode** is set to **Explicit**, sets the depth of the hole. |
| Padding | PreForm adds padding on both ends of the hole to ensure that the hole fully passes through the model. Adjust the **Padding** parameter to set the amount of padding added to each hole. |

- Click the location on the model where you want to drill the hole. A preview appears showing the hole location and depth.

[IMG] https://formlabs-media.formlabs.com/filer_public/38/e5/38e5e018-5861-40a7-aa5f-57da36c06468/drill-preview-3-pf-3-41.jpg (alt: Preview of hole to be drilled in a model using PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/38/e5/38e5e018-5861-40a7-aa5f-57da36c06468/drill-preview-3-pf-3-41.jpg (alt: Preview of hole to be drilled in a model using PreForm)

- Click elsewhere on the model to add another hole, or click **Delete** to remove a previewed hole.
- Click **Apply Edits**. PreForm drills the holes in the model.

[IMG] https://formlabs-media.formlabs.com/filer_public/2b/6c/2b6c4af5-8a1d-4bed-9df3-f7ec20ff2927/drill-complete-pf-3-41.jpg (alt: Hole drilled in a model using PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/2b/6c/2b6c4af5-8a1d-4bed-9df3-f7ec20ff2927/drill-complete-pf-3-41.jpg (alt: Hole drilled in a model using PreForm)
