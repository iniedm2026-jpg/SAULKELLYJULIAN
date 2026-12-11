# Automatic layout settings for SLA printing

URL: https://formlabs.com/global/support/Automatic-layout-settings-for-SLA-printing/
Descripción SEO: PreForm’s Layout settings allow users to organize the placement, spacing, and rotation of models in the build scene.
Tipo: support
Consultado: 2026-12-03


PreForm’s **Layout** settings lets you organize the placement, spacing, and rotation of models in the build scene. When using the automatic **Layout All** or [**Fill Build Platform**](/global/support/Creating-multiple-copies-with-shared-properties/) function, **Model Spacing** arranges models at a minimum distance, **Overlap Rafts** joins the rafts of multiple models without overlapping the models to save space and resin, and **Lock Rotation** maintains the model’s current orientation in the build scene.

### Layout settings

With **Model Spacing**, select the minimum spacing to preserve between models when laying out the build scene, including supports and rafts. Increasing the value spaces the parts out more and decreasing the value brings them closer together.
To arrange your models with PreForm:

- Import your models and orient and support them as needed.
- Click **Layout** on the toolbar to the left of the 3D scene. The **Layout** panel appears.
- Set your desired **Model Spacing**.
- Click **Layout All**. PreForm organizes the models in the build scene according to the settings chosen.

[IMG] https://formlabs-media.formlabs.com/filer_public/b6/46/b6469c09-52d2-42c2-a33b-ab4e8d7c06c0/preform-layout-model-spacing.png (alt: The Layout panel in PreForm with the Model Spacing info box highlighted.)

[IMG] https://formlabs-media.formlabs.com/filer_public/b6/46/b6469c09-52d2-42c2-a33b-ab4e8d7c06c0/preform-layout-model-spacing.png (alt: The Layout panel in PreForm with the Model Spacing info box highlighted.)

To arrange a subset of your models:

- Import your models and orient and support them as needed.
	
- Select one or more models.
	
- Click **Layout** on the toolbar to the left of the 3D scene. The **Layout** panel appears.
	
- Set your desired **Model Spacing**. 
	
- Click **Layout Selected**. PreForm organizes the selected models in the build scene according to the settings chosen. Any models not selected are not moved.

[IMG] https://formlabs-media.formlabs.com/filer_public/0d/5b/0d5b1b18-8713-423c-a218-b30d0b41a107/layout-selected-pf-3-62.png (alt: Layout Selection function)

[IMG] https://formlabs-media.formlabs.com/filer_public/0d/5b/0d5b1b18-8713-423c-a218-b30d0b41a107/layout-selected-pf-3-62.png (alt: Layout Selection function)

### Overlap Rafts

With **Overlap Rafts**, PreForm allows the rafts of multiple models to overlap to save space and resin. The models themselves do not overlap. Formlabs recommends overlapping rafts when printing small parts on build platforms with flexible print surfaces, such as the [Build Platform 2](/global/support/Printing-with-the-Build-Platform-2/#prepare).
If **Overlap Rafts** is selected, **Layout All** organizes the parts with the minimum spacing selected, not including supports and rafts. Selecting **Overlap Rafts** may not cause any rafts to overlap depending on your selected **Model Spacing**, the orientation of your models, and the size of the rafts on your models.
To overlap rafts with PreForm:

- Import your models and generate supports with rafts.
- Click **Layout** on the toolbar to the left of the 3D scene. The **Layout** panel appears.
- Select **Overlap Rafts**.
- Click **Layout All**. PreForm organizes the models in the build scene according to the settings chosen.

[IMG] https://formlabs-media.formlabs.com/filer_public/77/85/77853dcf-3183-4eca-b77c-dc21eecdf8e6/preform-layout-overlap-rafts.png (alt: The Layout panel in PreForm with the Overlap Rafts info box highlighted.)

[IMG] https://formlabs-media.formlabs.com/filer_public/77/85/77853dcf-3183-4eca-b77c-dc21eecdf8e6/preform-layout-overlap-rafts.png (alt: The Layout panel in PreForm with the Overlap Rafts info box highlighted.)

[IMG] https://formlabs-media.formlabs.com/filer_public/8e/2a/8e2a17af-9fac-4cd0-a0d5-ce7d6c46f720/small-models-overlap-raft-success.png (alt: Small models with overlapped support rafts in PreForm.)

[IMG] https://formlabs-media.formlabs.com/filer_public/8e/2a/8e2a17af-9fac-4cd0-a0d5-ce7d6c46f720/small-models-overlap-raft-success.png (alt: Small models with overlapped support rafts in PreForm.)

[IMG] https://formlabs-media.formlabs.com/filer_public/e7/ed/e7ed1bf8-efd9-41bf-bc86-2f8200a6287f/small-models-full-raft-failure.png (alt: Small models with full support rafts in PreForm.)

[IMG] https://formlabs-media.formlabs.com/filer_public/e7/ed/e7ed1bf8-efd9-41bf-bc86-2f8200a6287f/small-models-full-raft-failure.png (alt: Small models with full support rafts in PreForm.)

### Lock orientation

Some models may need to be oriented or positioned in a specific way to print successfully. PreForm allows you to restrict the model’s orientation and position before using the **Layout All** settings to prepare print jobs according to the selected spacing and layout settings.
**Lock Rotation** maintains the model’s current orientation in the build scene when using the automatic **Layout All** function.
To lock a model’s rotation:

- Import your models and orient and support them as needed.
- Click **Layout** on the toolbar to the left of the 3D scene. The **Layout** panel appears.
- Select **Lock Rotation**.
- Click **Layout All**. PreForm organizes the models in the build scene according to the settings chosen.

[IMG] https://formlabs-media.formlabs.com/filer_public/a3/57/a357950a-b392-4025-9f09-9bba81aa11b4/preform-layout-lock-rotation.png (alt: The Layout panel in PreForm with the Lock Rotation box highlighted.)

[IMG] https://formlabs-media.formlabs.com/filer_public/a3/57/a357950a-b392-4025-9f09-9bba81aa11b4/preform-layout-lock-rotation.png (alt: The Layout panel in PreForm with the Lock Rotation box highlighted.)
