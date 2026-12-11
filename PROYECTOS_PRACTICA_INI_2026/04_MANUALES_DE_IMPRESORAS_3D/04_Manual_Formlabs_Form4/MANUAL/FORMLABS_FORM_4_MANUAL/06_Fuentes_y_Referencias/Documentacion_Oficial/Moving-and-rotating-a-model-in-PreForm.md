# Moving and rotating a model in PreForm

URL: https://formlabs.com/global/support/Moving-and-rotating-a-model-in-PreForm/
Descripción SEO: Move, rotate, and select a base on your model to position it in a way that maximizes printability and preserves fine details.
Tipo: support
Consultado: 2026-12-03


[VIDEO] https://youtu.be/UexcexZ4sIw?si=IRg9WOQaDmBaulHw

Choosing which face of a model should point toward the build platform, and which face should point away, is a decision that affects more than just printability. The face that acts as a base is usually impacted the most by support marks that result in a rough surface finish. If preserving the fine details on your model is important, try orienting the model with that face away from the build platform.
For more orientation best practices, check the article [Model orientation best practices for SLA printing](https://support.formlabs.com//s/article/Model-Orientation).

### Rotating a model

Angle your model along the X, Y, and Z axes to orient it around the build platform.

- Select the model. Manipulators are overlaid on the model.

> [Warning] **Tip:**
> 
> In the menu bar, click** View > Show Manipulators > All** to display all manipulators. Select or deselect the **Scale**, **Orientation**, and **Translation** manipulators in **View > Show Manipulators**. To hide all manipulators, click **View > Show Manipulators > None**.

- Click **Orientation**. A dialogue box opens.
- To rotate:

- Click-and-drag along the sphere manipulator to spin the model freely.
- Click-and-drag on a ring to move the model along that axis.
- Enter a specific angle into an axis field.
- Click on an axis arrow.
- Hover the pointer over an axis field and use the scroll wheel.

> [Warning] **Note:**
> 
> Rotating a model along the X- or Y-axis removes supports. Rotating a model along the Z-axis does not change supports.

[IMG] https://formlabs-media.formlabs.com/filer_public/d0/ff/d0ff324a-e797-434a-b0ab-0b4267db6997/rotating-model-preform-3-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/d0/ff/d0ff324a-e797-434a-b0ab-0b4267db6997/rotating-model-preform-3-0.mp4

### Moving a model

Move a model to a different location on the build platform to create space for other parts or to prolong the life of a tank.

- Select the model. Manipulators are overlaid on the model.
- To move:

- Click-and-drag the **Move** manipulator to a new location on the build platform.
- Click-and-drag the selected model to a new location on the build platform.

> [Warning] **Tip:**
> 
> Click **Layout **to view the build platform from the top-down.

[IMG] https://formlabs-media.formlabs.com/filer_public/0e/9a/0e9ae358-0510-433d-b7c7-a36acc07eafd/move-model-preform-3-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/0e/9a/0e9ae358-0510-433d-b7c7-a36acc07eafd/move-model-preform-3-0.mp4

### Moving a model outside of the build volume

Starting with PreForm 3.62.0, you can move models outside the build volume. Use this feature to more easily arrange your models, determine if they will all fit in the current build, and decide if you should move them to a new build.

[IMG] https://formlabs-media.formlabs.com/filer_public/99/7e/997ec439-8c22-4750-8e05-11cc4a3934cb/move-model-outside-build-pf-3-62.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/99/7e/997ec439-8c22-4750-8e05-11cc4a3934cb/move-model-outside-build-pf-3-62.mp4

To move a model outside the build volume, click-and-drag it past the edge of the build volume. The model will stop moving at the edge of the build volume, but if you continue dragging, it pops past the edge.

To bring a model back into the build volume, click-and-drag it past the edge of the build volume—there is no resistance when dragging a model back in. Operations that change the layout of your models, like **Layout** (SLA) or **Pack** (SLS) also place the model back in the build volume.

To disable this feature, go to **PreForm > Preferences > General** and disable **Allow models outside the build volume**.

> [Warning] **Note:**
> 
> 	
> - Any models outside the build volume trigger the print validation message **Models Outside of Build Volume**.
> 	
> - Models that sit outside the build sort to the bottom of their build list in the **Project** panel, so you can find and select them together instead of scrolling a long list.
> 	
> - You can save builds that have models outside the build volume.
> 	
> - You cannot send a print job to the printer if there are any models outside the build volume. The **Print Now** or **Upload to Queue** button will be greyed out and inactive.

### Moving and rotating a model in 3D (SLS)

On Formlabs Fuse 1 generation printers, PreForm allows models to be placed anywhere within the build volume. The closer a model is to the bottom of the build volume, the sooner it begins to print during the print job.
PreForm provides users with a custom manipulator controls for Fuse 1 generation printers to make movement in three dimensions easier:

- To view the manipulators in PreForm, click **View > Show Manipulators > All** from the menu bar.
- To move a model on a single axis, click and drag the **arrow** controls. A black dot references your starting position as you drag.
- To move a model on a plane, click and drag the **rectangular plane** controls. A black dot references your starting position as you drag.
- To move a model on the XY plane, click and drag the model directly in the scene.
- To rotate a model on a single axis, click and drag the **arc rotation** controls. An arc shows the total rotation as you drag.
- To rotate the model freely, click and drag the **free rotation sphere** control in the center of the manipulator. This allows the model to spin freely.

Moving a model with the **arrow** controls

[IMG] https://formlabs-media.formlabs.com/filer_public/43/c9/43c9513c-a9d9-46a7-b0de-31c83099338b/movingandrotatingamodelwitharrows-3-28-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/43/c9/43c9513c-a9d9-46a7-b0de-31c83099338b/movingandrotatingamodelwitharrows-3-28-0.mp4

Moving a model with the **rectangular plane** controls

[IMG] https://formlabs-media.formlabs.com/filer_public/37/3d/373d7bc3-5442-4fd9-9145-1a95faf44f4a/movingandrotatingamodelrectangles-3-28-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/37/3d/373d7bc3-5442-4fd9-9145-1a95faf44f4a/movingandrotatingamodelrectangles-3-28-0.mp4

Moving a model directly by clicking and dragging

[IMG] https://formlabs-media.formlabs.com/filer_public/d4/4f/d44f9b54-37a0-4411-98d8-f7ce4bd24615/movingandrotatingamodeldragging-3-28-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/d4/4f/d44f9b54-37a0-4411-98d8-f7ce4bd24615/movingandrotatingamodeldragging-3-28-0.mp4

Moving a model with the **arc rotation** controls

[IMG] https://formlabs-media.formlabs.com/filer_public/47/2f/472f1bf4-d65e-455a-8e4e-00985cd9e279/movingandrotatingamodel-arcs-3-28-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/47/2f/472f1bf4-d65e-455a-8e4e-00985cd9e279/movingandrotatingamodel-arcs-3-28-0.mp4

Moving a model with the **free rotation sphere** control

[IMG] https://formlabs-media.formlabs.com/filer_public/f2/9c/f29c59a8-6f15-4739-99a5-7c34d4c2d319/movingandrotatingamodelwithcircle-3-28-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/f2/9c/f29c59a8-6f15-4739-99a5-7c34d4c2d319/movingandrotatingamodelwithcircle-3-28-0.mp4

> [Warning] **Note:**
> 
> If one or more selected models has locked rotation or translation, one or more of the manipulator controls may be disabled. Read about [Locking model orientation (SLS)](/global/support/Locking-model-orientation-SLS/) to learn more.

### Selecting a base

Preserve the fine details of your model by facing the smaller features away from the build platform.
To choose which side faces the build platform:

- Select the model. Manipulators are overlaid on the model.
- Click **Orientation**. A dialogue box opens.
- Click **Select Base…**. A window opens and the pointer appears as an orange arrow.
- Click a face of the model to point it toward the build platform.
- Click **Done**. The window closes.

> [Warning] **Tip:**
> 
> Press Command-Z (macOS) or CTRL+Z (Windows) to undo rotations, as well as other model operations.

[IMG] https://formlabs-media.formlabs.com/filer_public/22/bf/22bfbcc7-4be6-423c-b287-d019d0960b76/select-base-preform-3-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/22/bf/22bfbcc7-4be6-423c-b287-d019d0960b76/select-base-preform-3-0.mp4
