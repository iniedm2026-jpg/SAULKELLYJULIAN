# Supporting a model in PreForm

URL: https://formlabs.com/global/support/Supporting-a-model-PreForm/
Descripción SEO: Support structures improve print reliability and can be generated automatically from within PreForm or added manually.
Tipo: support
Consultado: 2026-12-03


Support structures reinforce overhangs and other delicate features. They should be [removed after the print is complete](https://support.formlabs.com//s/article/Form-2-Basic-Finishing-Steps). If a model is entirely self-supporting, then it can be [printed directly on the build platform without the need for supports](https://support.formlabs.com//s/article/Printing-directly-on-the-build-platform-in-PreForm).

[VIDEO] https://www.youtube.com/watch?v=JB8NDMeD5ms

> [Warning] **Note:**
> 
> In PreForm 3.51.0, Formlabs introduced a completely revamped support generation workflow that provides a more intuitive and powerful experience, particularly when manually editing supports. For steps specific to earlier versions of PreForm, expand the **PreForm 3.50.2 and earlier** sections of this article where they appear.

### Supporting models

Supports can be auto-generated or [added manually](https://support.formlabs.com//s/article/Advanced-Support-Structure-Settings#edit-manually). Adding more supports increases the likelihood of print success, but also increases the amount of post-processing work.

- Open models in PreForm.
- Click **Supports**. A dialog box opens.
- If you have no models selected, click **Auto-Generate All**. Supports are added to all models on the build platform. Otherwise, if you have one or more models selected, click **Auto-Generate Selected**. Supports are added to the selected models.

[IMG] https://formlabs-media.formlabs.com/filer_public/e0/82/e0823528-6c31-497f-8fb2-e0240d47fe91/autogenerate-supports-3-54.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/e0/82/e0823528-6c31-497f-8fb2-e0240d47fe91/autogenerate-supports-3-54.mp4

PreForm 3.50.2 and earlier

- Open models in PreForm.
- Click **Supports**. A dialog box opens.
- Click **Auto-Generate All**. Supports are added to all models on the build platform.

[IMG] https://formlabs-media.formlabs.com/filer_public/86/82/8682158e-630e-4de4-a43d-a1c4606bdd31/supports-auto-generate-preform-3-1.mp4 (alt: Auto-generating supports in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/86/82/8682158e-630e-4de4-a43d-a1c4606bdd31/supports-auto-generate-preform-3-1.mp4 (alt: Auto-generating supports in PreForm)

### Adding supports manually

If some parts of a model are [highlighted in red as undersupported](https://support.formlabs.com//s/article/Reducing-unsupported-minima-in-PreForm), add individual supports:

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Supports**. A dialog box opens.
- Click **Touchpoints Placements**. The panel expands.
- Click **Manual Placement**. PreForm switches to manual touchpoint placement mode. The model turns gray, and support touchpoints are shown as green dots.
- Click on the under-supported areas highlighted in red to add a touchpoint.
- Add multiple touchpoints by clicking and dragging your cursor across an under-supported area. Green touchpoints appear where clicked. Use **Brush Radius** and **Spacing** tools to change the size of the brush and the spacing between touchpoints.
- Click **Generate Geometry**. Supports are regenerated and remaining undersupported areas are highlighted in red.
- Click **Discard Edits > Discard** to revert your changes.

- Repeat until the model is fully supported.

[IMG] https://formlabs-media.formlabs.com/filer_public/8a/88/8a88cfcc-bade-4d1f-8c94-be9eb9b982a6/add-supports-preform-3-52.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/8a/88/8a88cfcc-bade-4d1f-8c94-be9eb9b982a6/add-supports-preform-3-52.mp4

PreForm 3.50.2 and earlier

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Supports**. A dialog box opens.
- Click **Edit…**. The model turns gray, and support touchpoints are shown as green dots.
- Click on the under-supported areas highlighted in red to add a touchpoint.
- Add multiple touchpoints by clicking and dragging your cursor across an under-supported area. Green touchpoints appear where clicked. Use **Brush Radius** and **Spacing** tools to change the size of the brush and the spacing between touchpoints.
- Click **Apply**. Supports are regenerated and remaining undersupported areas are highlighted in red.
- Repeat until the model is fully supported.

[IMG] https://formlabs-media.formlabs.com/filer_public/d5/fb/d5fb6b1e-fe49-4540-b9ed-4725a6e38669/add-manual-supports-pf-3-30-0.mp4 (alt: Adding manual supports in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/d5/fb/d5fb6b1e-fe49-4540-b9ed-4725a6e38669/add-manual-supports-pf-3-30-0.mp4 (alt: Adding manual supports in PreForm)

Automatically supporting all minima
If you are using PreForm 3.32.0 or later, click **Support All Minima** when editing supports manually to add touchpoints to all detected minima. Supporting all minima does not generally fully support a model, so you may need to add more supports to make your model printable.

[IMG] https://formlabs-media.formlabs.com/filer_public/c2/23/c223b534-ba45-4848-b5c4-b3dd3a816d42/support-all-minima-preform-3-32.mp4 (alt: Supporting all minima in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/c2/23/c223b534-ba45-4848-b5c4-b3dd3a816d42/support-all-minima-preform-3-32.mp4 (alt: Supporting all minima in PreForm)

> [Warning] **Tip:**
> 
> PreForm 3.32.0 and later: If you are working with multiple models, click the crosshair icon next to **Unsupported Minima Detected** to select the model or models with unsupported minima. Click the crosshair icon next to **Models Need More Support** to select the model or models that are not supported sufficiently.

### Removing a touchpoint

To delete a touchpoint:

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Supports**. A dialog box opens.
- Click **Touchpoints Placements**. The panel expands.
- Click **Manual Placement**. PreForm switches to manual touchpoint placement mode. The model turns gray, and support touchpoints are shown as green dots.
- Click **Select & Edit**. The supports brush switches modes and the red spacing circle disappears.
- Hover over an existing touchpoint with the pointer. The touchpoint turns red.
- Click on the red touchpoint. The touchpoint disappears.
- Click **Generate Structure**. Supports are regenerated and the selected touchpoint is removed.

[IMG] https://formlabs-media.formlabs.com/filer_public/c0/49/c0495e10-503d-4afa-9fc9-374388faf241/supports-manual-delete-preform-3-52.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/c0/49/c0495e10-503d-4afa-9fc9-374388faf241/supports-manual-delete-preform-3-52.mp4

PreForm 3.50.2 and earlier

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Supports**. A dialog box opens.
- Click **Edit…**. The model turns gray and supports are shown as green touchpoints.
- Hover over an existing touchpoint with the pointer. The touchpoint turns red.
- Click on the red touchpoint. The touchpoint disappears. Click and drag on multiple touchpoints to remove them from the model.
- Click **Apply**. Supports are regenerated and the selected touchpoint is removed.

[IMG] https://formlabs-media.formlabs.com/filer_public/bd/6e/bd6e47f6-0eb1-48ed-a95d-466454ec582f/supports-manual-delete-preform-3-1.mp4 (alt: Manually deleting supports in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/bd/6e/bd6e47f6-0eb1-48ed-a95d-466454ec582f/supports-manual-delete-preform-3-1.mp4 (alt: Manually deleting supports in PreForm)

### Editing multiple touchpoints at once

Select several touchpoints at a time to apply the same edits to a group. To edit multiple touchpoints:

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Supports**. A dialog box opens.
- Click **Touchpoints Placements**. The panel expands.
- Click **Manual Placement**. PreForm switches to manual touchpoint placement mode. The model turns gray, and support touchpoints are shown as green dots.
- Click **Select & Edit**. The supports brush switches modes and the red spacing circle disappears.
- To select multiple touchpoints, do one of the following:
- Click-and-drag the pointer to select multiple touchpoints. The selected touchpoints turn blue.
- Hold the SHIFT key and click multiple touchpoints, one at a time. The selected touchpoints turn blue.

- To edit, do one of the following:
- Enter a number into the **Touchpoint Size** field.
- Click an arrow in the **Touchpoint Size** field.
- Hover the pointer over the **Touchpoint Size** field and use the scroll wheel.

- To delete, do one of the following:
- Press the **Delete** key.
- Press the **Backspace** key.

- Click **Generate Structure**. Supports are regenerated.

[IMG] https://formlabs-media.formlabs.com/filer_public/40/63/4063f025-1992-4f44-afc1-08742fcd1d01/supports-multiple-edits-preform-3-52.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/40/63/4063f025-1992-4f44-afc1-08742fcd1d01/supports-multiple-edits-preform-3-52.mp4

PreForm 3.50.2 and earlier

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Supports**. A dialog box opens.
- Click **Edit…**. The model turns gray, and support touchpoints are shown as green dots.
- To select multiple touchpoints, do one of the following:
- Click-and-drag the pointer to select multiple touchpoints. The selected touchpoints turn blue.
- Hold the SHIFT key and click multiple touchpoints, one at a time. The selected touchpoints turn blue.

- To edit, do one of the following:
- Enter a number into the **Touchpoint Size** field.
- Click an arrow in the **Touchpoint Size** field.
- Hover the pointer over the **Touchpoint Size** field and use the scroll wheel.

- To delete, do one of the following:
- Press the **Delete** key.
- Press the **Backspace** key.

- Click **Apply**. Supports are regenerated.

[IMG] https://formlabs-media.formlabs.com/filer_public/34/d8/34d8f21b-0acd-4635-9fc1-35fe3bc80ad6/supports-multiple-edits-preform-3-1.mp4 (alt: Editing multiple support touchpoints in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/34/d8/34d8f21b-0acd-4635-9fc1-35fe3bc80ad6/supports-multiple-edits-preform-3-1.mp4 (alt: Editing multiple support touchpoints in PreForm)

### Saving changes

After supporting your model for maximum printability, [save your work as a FORM file](https://support.formlabs.com//s/article/Saving-changes-in-PreForm) to keep changes to the support settings.

[IMG] https://formlabs-media.formlabs.com/filer_public/0c/50/0c5075b1-c4cf-4a22-8fe8-1c4d0d00cc7b/save-as-preform-3-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/0c/50/0c5075b1-c4cf-4a22-8fe8-1c4d0d00cc7b/save-as-preform-3-0.mp4

### Supporting models using preset profiles (PreForm 3.51.0–3.59.1)

In PreForm versions from 3.51.0 through 3.59.1, for select resins and layer thicknesses on Form 4 and Form 4L generation printers, you could use alternative support generation presets for more flexibility and control without having to edit advanced parameters. Formlabs removed these presets in PreForm 3.60.0. Users who relied on a specific preset can download them from the tables below. Expand the section for your printer below for a list of download links.

**Form 4 generation**

A collection of all FPS files is available [here](https://media.formlabs.com/web/97dd10894c6f3be0/form-4-form-4b-support-presets--preform-3-51-0-3-59-1-/).

| Resin | Layer thickness | FPS files |
| --- | --- | --- |
| Black Resin V5 | 25 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/d8e9f492-3539-401b-a97f-59b8b509c836/Formlabs-Black-V5-Form-4-25-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/b360def0-fad0-4f68-be00-5764c2bbcf54/Formlabs-Black-V5-Form-4-25-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/33c2936b-4448-440a-a6c4-9bbcdd4bb951/Formlabs-Black-V5-Form-4-25-um-v1-0-Supports-V2.fps?download) |
| Black Resin V5 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/9ea297d6-4e52-4e15-82bd-738cb0aab7cc/Formlabs-Black-V5-Form-4-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/9765316a-8696-4d2f-a57b-b4f65d871a34/Formlabs-Black-V5-Form-4-50-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/4fe287dd-080a-4e6e-bd57-fedf5c741bbd/Formlabs-Black-V5-Form-4-50-um-v1-2-Supports-V2.fps?download) |
| Black Resin V5 | 100 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/809c6b3d-af09-4257-b6f5-e866c0fd4427/Formlabs-Black-V5-Form-4-100-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/f53466d5-7fcd-464a-8982-abc46f849619/Formlabs-Black-V5-Form-4-100-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/5b1f35a6-b6e3-4261-ad96-4467db76dfbb/Formlabs-Black-V5-Form-4-100-um-v1-2-Supports-V2.fps?download) |
| Clear Cast Resin V1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/a16efac1-a011-4b24-9152-7503d931a10a/Formlabs-Clear-Cast-V1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/2655143e-a247-49f1-be39-49e7b1fb556e/Formlabs-Clear-Cast-V1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Clear Cast Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/b73d28b2-1c8c-43b0-8c54-6a4659fc45a0/Formlabs-Clear-Cast-V1-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/4c8d2d6b-5f10-45ad-b12a-9174699266e9/Formlabs-Clear-Cast-V1-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Clear Resin V5 | 25 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/294066e0-78f7-44ef-9a5b-29e86944972a/Formlabs-Clear-V5-Form-4-25-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/b6c51419-1088-449a-977c-7a7ea71223b6/Formlabs-Clear-V5-Form-4-25-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/dab3e974-8ce0-47e6-8803-a5c46a81a5ee/Formlabs-Clear-V5-Form-4-25-um-v1-0-Supports-V2.fps?download) |
| Clear Resin V5 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/f0d2907b-226e-428a-96c8-ab47f187d92f/Formlabs-Clear-V5-Form-4-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/9084fe6d-96ff-4f33-91fe-c99ed95f9669/Formlabs-Clear-V5-Form-4-50-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/3ff38df1-c78b-46ee-9a8d-af9e1a0ef7c4/Formlabs-Clear-V5-Form-4-50-um-v1-2-Supports-V2.fps?download) |
| Clear Resin V5 | 100 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/d1422875-6dc3-411b-91b0-b7f614e83a3b/Formlabs-Clear-V5-Form-4-100-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/11ac7950-b846-41b4-aada-912be79df269/Formlabs-Clear-V5-Form-4-100-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/f06491a5-43d8-4964-8238-f4c5a8048834/Formlabs-Clear-V5-Form-4-100-um-v1-2-Supports-V2.fps?download) |
| Durable Resin V2.1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/3c84b22b-47d8-4d11-b409-0e5ff2078330/Formlabs-Durable-V2-1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/3f16b4e6-7b38-4292-a09d-0c7da4ee1ab6/Formlabs-Durable-V2-1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Durable Resin V2.1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/b90a607b-fc8c-4edc-b2ba-5ca335f075ca/Formlabs-Durable-V2-1-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/ae4a4a85-7792-4842-a2a2-ef9a212f3e95/Formlabs-Durable-V2-1-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| ESD Resin V1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/af1f67c2-fd70-4d7a-80b6-59be523c4446/Formlabs-ESD-V1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/b1e5cab5-1bba-4bba-a068-d7e03fb7ff64/Formlabs-ESD-V1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| ESD Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/94696f5e-e163-41e6-8b04-2da799d3f743/Formlabs-ESD-V1-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/28709289-f2c5-45ba-b8ce-945ebdb89a12/Formlabs-ESD-V1-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Fast Model Resin V1 | 100 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/9b992356-9052-4cc9-b419-d3f164726386/Formlabs-Fast-Model-V1-Form-4-100-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/eff3f59e-eb79-486c-9602-f47d9c088bc5/Formlabs-Fast-Model-V1-Form-4-100-um-v1-1-Smaller-Touchpoints.fps?download) |
| Fast Model Resin V1 | 200 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/5552322a-4511-4935-a0a8-e13849299ae0/Formlabs-Fast-Model-V1-Form-4-200-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/7569ff5d-56dd-4c56-beaf-4180c3adf6a6/Formlabs-Fast-Model-V1-Form-4-200-um-v1-1-Smaller-Touchpoints.fps?download) |
| Flame Retardant Resin V1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/6116d6b1-66fd-43bb-ae74-b1f9a9275fcb/Formlabs-Flame-Retardant-V1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/e5ac697f-7c92-4867-b79d-e66db3c2c7b7/Formlabs-Flame-Retardant-V1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Flame Retardant Resin V1 | 100 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/3607de25-8157-4398-be83-0ae6135e2593/Formlabs-Flame-Retardant-V1-Form-4-100-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/c1470ac1-dc48-4fac-8459-889e27db89ab/Formlabs-Flame-Retardant-V1-Form-4-100-um-v1-1-Smaller-Touchpoints.fps?download) |
| Grey Resin V5 | 25 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/b902b453-b21f-45ee-b1b6-43bd99bc8a8a/Formlabs-Grey-V5-Form-4-25-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/ce8b0223-7383-430f-8143-496c0e6e1cf6/Formlabs-Grey-V5-Form-4-25-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/ed3d3598-f9bd-42e6-b532-95bb6a2908c1/Formlabs-Grey-V5-Form-4-25-um-v1-0-Supports-V2.fps?download) |
| Grey Resin V5 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/b7f4db82-5639-40bd-a213-5f0c7de14b98/Formlabs-Grey-V5-Form-4-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/c33f9ebc-4f41-4c09-a51e-1cd8c4981422/Formlabs-Grey-V5-Form-4-50-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/19148b99-0a35-402a-881e-ea70867fd3b5/Formlabs-Grey-V5-Form-4-50-um-v1-2-Supports-V2.fps?download) |
| Grey Resin V5 | 100 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/d3c6b6dd-762a-47e8-a44d-6262b5d71363/Formlabs-Grey-V5-Form-4-100-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/2a034128-d363-4506-874f-247522366c66/Formlabs-Grey-V5-Form-4-100-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/66ace866-85a7-4010-9fbe-29c7f1464bbd/Formlabs-Grey-V5-Form-4-100-um-v1-2-Supports-V2.fps?download) |
| High Temp Resin V2 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/b41572c1-16fa-4b3e-ad94-e33a1cabd294/Formlabs-High-Temp-V2-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/dffb3f60-06c9-4900-9bfe-9d769dd5fcef/Formlabs-High-Temp-V2-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| High Temp Resin V2 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/eba063bc-6c86-48dc-b498-dd5b89fcb012/Formlabs-High-Temp-V2-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/8c5931dd-e4a6-4c41-b354-fafa7f1a10a9/Formlabs-High-Temp-V2-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Precision Model Resin V1 | 25 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/2fd3842a-da20-4f19-9a05-885f8f756171/Formlabs-Precision-Model-V1-Form-4-25-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/fa32ee2a-1e75-425c-bc56-51e4ec65d0c8/Formlabs-Precision-Model-V1-Form-4-25-um-v1-1-Smaller-Touchpoints.fps?download) |
| Precision Model Resin V1 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/df21dd30-539b-4ea0-a6b4-72cc8d260258/Formlabs-Precision-Model-V1-Form-4-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/0db510e2-2821-47a1-b091-d493419c2239/Formlabs-Precision-Model-V1-Form-4-50-um-v1-2-Smaller-Touchpoints.fps?download) |
| Precision Model Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/c6d27960-6cf5-4969-a725-f6b9ea02a51b/Formlabs-Precision-Model-V1-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/82ea9aef-4f7c-4d46-9a44-2bae5d7784b6/Formlabs-Precision-Model-V1-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Rigid 10K Resin V1.1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/65290598-ae75-4184-a80c-4a4e11018356/Formlabs-Rigid-10K-V1-1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/e2bd9781-feb7-412d-a22a-64f045770599/Formlabs-Rigid-10K-V1-1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Rigid 10K Resin V1.1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/f4999b1c-8853-4281-8f6c-77a775d6d3bc/Formlabs-Rigid-10K-V1-1-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/4b94828e-9a47-45d9-b4e9-28b0ecc72530/Formlabs-Rigid-10K-V1-1-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Rigid 4000 Resin V1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/5e3ef283-3a3a-4bd6-9ca2-7030722db987/Formlabs-Rigid-4000-V1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/018f9a62-e52b-453e-a2b9-32487d3aaea8/Formlabs-Rigid-4000-V1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Rigid 4000 Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/79b8c292-cb34-4d22-964e-b1682ea5a843/Formlabs-Rigid-4000-V1-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/b73522f8-d5b5-48c3-ab70-c172dcf5e6a5/Formlabs-Rigid-4000-V1-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Tough 1000 Resin V1 | 100 μm | [Supports V2 (v1.0)](https://media.formlabs.com/asset/7a7c447f-db74-4efd-9dcd-c20c7108cba6/Formlabs-Tough-1000-V1-Form-4-100-um-v1-0-Supports-V2.fps?download) |
| Tough 1500 Resin V1.1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/3f2d5fa1-63df-4fb8-80f7-c7b65375edc3/Formlabs-Tough-1500-V1-1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/75c612c2-4637-44c3-8cad-994c1405fbc8/Formlabs-Tough-1500-V1-1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Tough 1500 Resin V1.1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/3213ba89-1957-4117-803d-8e6621da0989/Formlabs-Tough-1500-V1-1-Form-4-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/bbb63aab-d8d8-4010-b941-13cf2834e85a/Formlabs-Tough-1500-V1-1-Form-4-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Tough 1500 Resin V2 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/a92167f3-7c03-4e9b-99e6-46af2ffb2aa7/Formlabs-Tough-1500-V2-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/f2e33c2f-9153-4b4a-bc38-27360d3fa9c3/Formlabs-Tough-1500-V2-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/cae90c04-6470-45f3-924b-59e28dc6fab1/Formlabs-Tough-1500-V2-Form-4-50-um-v1-0-Supports-V2.fps?download) |
| Tough 1500 Resin V2 | 100 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/96f80dfd-70ad-4011-adf1-b9888279606e/Formlabs-Tough-1500-V2-Form-4-100-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/2beea853-51b3-4e20-b5c7-504eab4f7b09/Formlabs-Tough-1500-V2-Form-4-100-um-v1-1-Smaller-Touchpoints.fps?download) |
| Tough 2000 Resin V1.1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/9144c042-d81a-494a-bfdc-1a782a698e59/Formlabs-Tough-2000-V1-1-Form-4-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/f1010631-49ff-4a65-826c-ce7ed3d619ca/Formlabs-Tough-2000-V1-1-Form-4-50-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/0cf96fdc-26ba-4573-933b-818e000fcef8/Formlabs-Tough-2000-V1-1-Form-4-50-um-v1-0-Supports-V2.fps?download) |
| Tough 2000 Resin V1.1 | 100 μm | [Reduced Density (v2.0)](https://media.formlabs.com/asset/79bef260-6cdd-4225-8889-31f60cd19be8/Formlabs-Tough-2000-V1-1-Form-4-100-um-v2-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v2.0)](https://media.formlabs.com/asset/8b5a65c3-2f17-4578-8257-6d1f6c8467e5/Formlabs-Tough-2000-V1-1-Form-4-100-um-v2-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v2.0)](https://media.formlabs.com/asset/9eeb28d8-ea09-4814-9f7c-e470b2b6b441/Formlabs-Tough-2000-V1-1-Form-4-100-um-v2-0-Supports-V2.fps?download) |
| White Resin V5 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/d0285d4d-c8ea-4116-8d59-83f71d4a9e88/Formlabs-White-V5-Form-4-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/c0f81241-6c75-45b8-aec8-d1d08d918571/Formlabs-White-V5-Form-4-50-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/f6541e7a-fee8-4e49-8950-79d4f4ebe1b4/Formlabs-White-V5-Form-4-50-um-v1-2-Supports-V2.fps?download) |
| White Resin V5 | 100 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/d9a70685-fd24-41b9-8cb1-f2449d0db167/Formlabs-White-V5-Form-4-100-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/67061679-440a-4e3a-8114-92f074ac4a4a/Formlabs-White-V5-Form-4-100-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/92fd2e9e-619b-4bf9-9f92-711289d144f9/Formlabs-White-V5-Form-4-100-um-v1-2-Supports-V2.fps?download) |

**Form 4L generation**

A collection of all FPS files is available [here](https://media.formlabs.com/web/da0184d50cdd4bbd/form-4l-form-4bl-support-presets--preform-3-51-0-3-59-1-/).

| Resin | Layer thickness | FPS files |
| --- | --- | --- |
| Black Resin V5 | 25 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/b77acead-9ce4-40aa-bd2b-bd91b563e70e/Formlabs-Black-V5-Form-4L-25-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/8bcc6a61-deff-47fd-b091-0ac2ea9ca58f/Formlabs-Black-V5-Form-4L-25-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/e015aaf6-efad-451c-b0ee-a203a34606cd/Formlabs-Black-V5-Form-4L-25-um-v1-0-Supports-V2.fps?download) |
| Black Resin V5 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/2642307f-36d6-49e3-b3dc-e55e8b984c04/Formlabs-Black-V5-Form-4L-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/400058e0-7f38-44d7-a139-4c9edbd02050/Formlabs-Black-V5-Form-4L-50-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/87a72394-86f0-4891-a44f-657e10ef69f4/Formlabs-Black-V5-Form-4L-50-um-v1-2-Supports-V2.fps?download) |
| Black Resin V5 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/42378435-6c64-4305-8d5b-8b4195ef4194/Formlabs-Black-V5-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/b9ef2d3c-d125-4a7e-9f11-c116a1e6cd48/Formlabs-Black-V5-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/fea282d9-0a4c-4aba-913e-5cd252f3a1aa/Formlabs-Black-V5-Form-4L-100-um-v1-0-Supports-V2.fps?download) |
| Clear Cast Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/b5b6b5b6-57f0-4a5e-b50e-b1eaf256ff87/Formlabs-Clear-Cast-V1-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/aa231d34-d038-4e01-ba0c-7b46958b74ed/Formlabs-Clear-Cast-V1-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Clear Resin V5 | 25 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/8c295cd1-9cf4-4d6c-99d9-f2a731d104a9/Formlabs-Clear-V5-Form-4L-25-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/646404ae-b486-4d60-ac95-9707c8b2b326/Formlabs-Clear-V5-Form-4L-25-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/2ad41874-fc15-4edb-abe8-bb9b11971c52/Formlabs-Clear-V5-Form-4L-25-um-v1-0-Supports-V2.fps?download) |
| Clear Resin V5 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/26c4f4fa-fcd3-4b7b-a8b6-fcb8c2b657ee/Formlabs-Clear-V5-Form-4L-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/5f1da273-c5a5-4fcb-a283-8f4e2fd95518/Formlabs-Clear-V5-Form-4L-50-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/e81f375a-c868-4324-9cb5-11c1b04c417b/Formlabs-Clear-V5-Form-4L-50-um-v1-2-Supports-V2.fps?download) |
| Clear Resin V5 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/05082aed-b600-4e3a-a743-6c84b9212f67/Formlabs-Clear-V5-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/9fb77a3f-7329-42f3-8979-82649f4eec73/Formlabs-Clear-V5-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/982e9de6-79aa-4292-b1f3-742e2536fba7/Formlabs-Clear-V5-Form-4L-100-um-v1-0-Supports-V2.fps?download) |
| Durable Resin V2.1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/d32df30e-c94a-4e63-aad6-667cb389917f/Formlabs-Durable-V2-1-Form-4L-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/dcb823bc-8c8f-4a04-9be8-b8853d54db4b/Formlabs-Durable-V2-1-Form-4L-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Durable Resin V2.1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/15d0a6d1-72be-44e2-b6e7-2a079f3504ec/Formlabs-Durable-V2-1-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/4c8e6064-c7ee-48c1-90e0-17ecf8363adb/Formlabs-Durable-V2-1-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| ESD Resin V1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/68538ade-16c0-4333-be53-9936783b8aec/Formlabs-ESD-V1-Form-4L-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/6168419f-19b3-49cd-af5d-bc3c2ab26d34/Formlabs-ESD-V1-Form-4L-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| ESD Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/c5729ecd-e501-4602-bdcf-3d2bbbe49de5/Formlabs-ESD-V1-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/8a73c265-87ec-4515-be91-7f7a1dae61df/Formlabs-ESD-V1-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Fast Model Resin V1 | 100 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/355e4910-e44c-40b8-b39c-f63be7dd4fc7/Formlabs-Fast-Model-V1-Form-4L-100-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/0278a564-7b9f-499f-bb34-900339a39f40/Formlabs-Fast-Model-V1-Form-4L-100-um-v1-1-Smaller-Touchpoints.fps?download) |
| Fast Model Resin V1 | 200 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/47138e7b-95f0-47ba-aa4b-a8cfa4c8e893/Formlabs-Fast-Model-V1-Form-4L-200-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/44d8d870-d3ac-4c8b-996f-15da6f232984/Formlabs-Fast-Model-V1-Form-4L-200-um-v1-0-Smaller-Touchpoints.fps?download) |
| Flame Retardant Resin V1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/c92ef3f2-d19d-44dd-89cb-a3b5c669dee2/Formlabs-Flame-Retardant-V1-Form-4L-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/84cc68b9-67a1-47c2-9749-8c16598b45ad/Formlabs-Flame-Retardant-V1-Form-4L-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Flame Retardant Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/68476fd7-2481-4269-a9cf-09a0eab54f98/Formlabs-Flame-Retardant-V1-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/36e92403-6c2a-4c03-b983-85a9ea8f56f4/Formlabs-Flame-Retardant-V1-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Grey Resin V5 | 25 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/00437a6a-1310-4181-85c2-d85e7289ee58/Formlabs-Grey-V5-Form-4L-25-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/78f3d472-3213-4801-b789-12d58d4acc00/Formlabs-Grey-V5-Form-4L-25-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/c2d0b9f7-c70f-4acd-8950-17a22aae1635/Formlabs-Grey-V5-Form-4L-25-um-v1-0-Supports-V2.fps?download) |
| Grey Resin V5 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/9a9544b7-7d33-4120-8120-21b4b5cd6df6/Formlabs-Grey-V5-Form-4L-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/a363f6bc-90c0-4b0a-8831-1383505ead7c/Formlabs-Grey-V5-Form-4L-50-um-v1-2-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.2)](https://media.formlabs.com/asset/3e8eda71-6d18-4129-b08f-a6f6d8d1625e/Formlabs-Grey-V5-Form-4L-50-um-v1-2-Supports-V2.fps?download) |
| Grey Resin V5 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/36ad6ea7-3fa4-41dc-8c35-235b9259bc27/Formlabs-Grey-V5-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/666030ca-7c19-4113-8ff5-5a479e9372b7/Formlabs-Grey-V5-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/d8c06f09-0f32-4aa0-80f4-f4f94e0b2540/Formlabs-Grey-V5-Form-4L-100-um-v1-0-Supports-V2.fps?download) |
| Grey Resin V5 | 150 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/bcde9578-1ecc-4820-b09b-1a5a4bf6f337/Formlabs-Grey-V5-Form-4L-150-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/a4d57cb9-12bf-4f65-a922-ca9c78252e0b/Formlabs-Grey-V5-Form-4L-150-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/bc52719f-0d24-4113-9bfc-8cbf6fb7b873/Formlabs-Grey-V5-Form-4L-150-um-v1-0-Supports-V2.fps?download) |
| High Temp Resin V2 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/0d861fd9-6c29-4a7f-9e12-7ef626356d4e/Formlabs-High-Temp-V2-Form-4L-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/c99b4d16-0c14-4f9e-9d25-885ab110e39f/Formlabs-High-Temp-V2-Form-4L-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| High Temp Resin V2 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/02b8eb4e-ba24-44d9-a5a1-e71c4e3f695e/Formlabs-High-Temp-V2-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/9d56f3ce-80a8-4e30-a9c3-e1d4591927af/Formlabs-High-Temp-V2-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Precision Model Resin V1 | 25 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/02c95adb-8da3-4493-83ec-697c29184f52/Formlabs-Precision-Model-V1-Form-4L-25-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/1a6fde03-354d-40e8-bf7d-dbbf0fe30c58/Formlabs-Precision-Model-V1-Form-4L-25-um-v1-0-Smaller-Touchpoints.fps?download) |
| Precision Model Resin V1 | 50 μm | [Reduced Density (v1.2)](https://media.formlabs.com/asset/7b3bc0cc-40d3-47c1-ad34-5fd9408d3511/Formlabs-Precision-Model-V1-Form-4L-50-um-v1-2-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.2)](https://media.formlabs.com/asset/081f6483-7906-46dd-a3a8-6e80722e385c/Formlabs-Precision-Model-V1-Form-4L-50-um-v1-2-Smaller-Touchpoints.fps?download) |
| Precision Model Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/aa6a48be-a3a4-4b59-b46f-451f101ef402/Formlabs-Precision-Model-V1-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/d530c9c8-a0b8-4122-910d-e34021fc8c19/Formlabs-Precision-Model-V1-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Rigid 10K Resin V1.1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/1ef4c677-37c9-452d-bc89-b32053a24e5b/Formlabs-Rigid-10K-V1-1-Form-4L-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/68a54fc9-44f9-45c0-aa9d-a0fcc639e31a/Formlabs-Rigid-10K-V1-1-Form-4L-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Rigid 10K Resin V1.1 | 100 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/fb68eeed-61bb-4b15-a7a3-7c254d44f129/Formlabs-Rigid-10K-V1-1-Form-4L-100-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/c07cf0e3-25f1-4836-848a-f597cf501d5b/Formlabs-Rigid-10K-V1-1-Form-4L-100-um-v1-1-Smaller-Touchpoints.fps?download) |
| Rigid 4000 Resin V1 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/8308130b-6972-42a6-8685-dfd7871b2db7/Formlabs-Rigid-4000-V1-Form-4L-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/3569e046-d54f-4995-abd7-5ef386b61e13/Formlabs-Rigid-4000-V1-Form-4L-50-um-v1-0-Smaller-Touchpoints.fps?download) |
| Rigid 4000 Resin V1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/da75d695-0e4a-4bcc-973d-41af3458afd9/Formlabs-Rigid-4000-V1-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/07ea74e6-a790-47ca-b45f-bfc552bf47e8/Formlabs-Rigid-4000-V1-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) |
| Tough 1500 Resin V1.1 | 100 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/1cf8039e-4ccc-453e-8ffd-4a4cc92b6c6c/Formlabs-Tough-1500-V1-1-Form-4L-100-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/97a0c563-8dd8-4b51-bcf1-b0d2969b2d8b/Formlabs-Tough-1500-V1-1-Form-4L-100-um-v1-1-Smaller-Touchpoints.fps?download) |
| Tough 1500 Resin V2 | 50 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/e68d65f2-ea3b-4016-ac62-52ae98f30405/Formlabs-Tough-1500-V2-Form-4L-50-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/f5b10786-5cfb-4b2f-a211-3ad8ff1cfb74/Formlabs-Tough-1500-V2-Form-4L-50-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/4e7066c6-b831-4bdd-b91e-3878de9322e2/Formlabs-Tough-1500-V2-Form-4L-50-um-v1-0-Supports-V2.fps?download) |
| Tough 1500 Resin V2 | 100 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/8f281697-2445-4e50-b723-2e8f3d1ff00d/Formlabs-Tough-1500-V2-Form-4L-100-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/eeb4a2e5-bf5d-4325-8d7c-bef2507cc697/Formlabs-Tough-1500-V2-Form-4L-100-um-v1-1-Smaller-Touchpoints.fps?download) |
| Tough 2000 Resin V1.1 | 50 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/ae0b5036-3bff-44c1-99d9-fd7e1550ca37/Formlabs-Tough-2000-V1-1-Form-4L-50-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/a81fdf21-863c-46fa-b89a-9b48fba55015/Formlabs-Tough-2000-V1-1-Form-4L-50-um-v1-1-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.1)](https://media.formlabs.com/asset/afd5cbde-eac9-4c07-baa5-6eb1f6568bf0/Formlabs-Tough-2000-V1-1-Form-4L-50-um-v1-1-Supports-V2.fps?download) |
| Tough 2000 Resin V1.1 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/eaa0fa7f-58f5-4a02-9f91-42511e1cb432/Formlabs-Tough-2000-V1-1-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/92621b13-3fad-4391-a34e-ec69b703eac8/Formlabs-Tough-2000-V1-1-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/761b627d-d85b-4f1a-953b-98e195cf61f7/Formlabs-Tough-2000-V1-1-Form-4L-100-um-v1-0-Supports-V2.fps?download) |
| White Resin V5 | 50 μm | [Reduced Density (v1.1)](https://media.formlabs.com/asset/c0ca292e-d637-4468-8f66-fc03a4f54c54/Formlabs-White-V5-Form-4L-50-um-v1-1-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.1)](https://media.formlabs.com/asset/69a23c88-5ad6-4c06-bea3-a793abe75218/Formlabs-White-V5-Form-4L-50-um-v1-1-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.1)](https://media.formlabs.com/asset/b640449a-aa01-45c4-83e8-0d28a9adfa99/Formlabs-White-V5-Form-4L-50-um-v1-1-Supports-V2.fps?download) |
| White Resin V5 | 100 μm | [Reduced Density (v1.0)](https://media.formlabs.com/asset/852d4606-6064-4d7d-89e8-e4ac6c9f367f/Formlabs-White-V5-Form-4L-100-um-v1-0-Reduced-Density.fps?download) / [Smaller Touchpoints (v1.0)](https://media.formlabs.com/asset/ee794833-8c40-4e19-b400-896b67d3274f/Formlabs-White-V5-Form-4L-100-um-v1-0-Smaller-Touchpoints.fps?download) / [Supports V2 (v1.0)](https://media.formlabs.com/asset/d4f8b9b5-8d8e-429e-a47f-7afa483cbeaf/Formlabs-White-V5-Form-4L-100-um-v1-0-Supports-V2.fps?download) |

