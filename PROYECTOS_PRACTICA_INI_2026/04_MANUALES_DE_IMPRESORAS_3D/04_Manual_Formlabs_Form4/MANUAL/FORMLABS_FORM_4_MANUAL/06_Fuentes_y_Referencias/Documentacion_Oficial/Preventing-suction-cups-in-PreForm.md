# Preventing suction cups in PreForm

URL: https://formlabs.com/global/support/Preventing-suction-cups-in-PreForm/
Descripción SEO: Resolve and prevent suction cups when preparing hollow and concave geometries for printing in PreForm.
Tipo: support
Consultado: 2026-12-03


"Cups" refer to hollow volumes or cavities in a model. Hollow volumes and concave geometries require more careful attention to the model orientation.
Pointing the opening of the cavity face upward in PreForm traps air between the part and the resin tank as the build platform lowers the cavity against the bottom of the resin tank during printing.
The resulting suction can cause separation between printed layers, structural defects, warping, and print failures, all of which can contaminate resin, damage the resin tank, or cause resin spills.

[VIDEO] https://youtu.be/nvszFYbPBGA?si=HvwRE8JiXtF-j9WQ

> [Warning] **Tip:**
> 
> For models that contain internal or enclosed hollows (e.g., a hollow sphere), use a 3D design software to either fill the hollow or [add drainage holes](https://support.formlabs.com//s/article/Design-Models-for-Printability#resin-drainage) to minimize suction during printing.

### Enabling Show Cups in PreForm

Suction cups that reduce printability are highlighted in yellow.
To see suction cups highlighted in yellow:

- Click the **<** button. The **Job Info** dialog box opens.
- Enable **Show Cups**. The toggle turns blue and suction cups are highlighted in yellow.

[IMG] https://formlabs-media.formlabs.com/filer_public/ef/36/ef362c19-7b73-4a4a-b580-5d1bb8c2fc6e/enable-cups-preform-3-1.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/ef/36/ef362c19-7b73-4a4a-b580-5d1bb8c2fc6e/enable-cups-preform-3-1.mp4

> [Warning] **Tip:**
> 
> PreForm 3.32.0 and later: If you are working with multiple models, click the crosshair icon next to **Cup Detected** to select the model or models with a detected cup.

### Resolving suction cups in PreForm

**Step 1: Rotate the model with the cavity opening face downward**
[Rotate](https://support.formlabs.com//s/article/Moving-and-rotating-a-model-in-PreForm) the highlighted areas using the **Orientation** tool so that the opening of the cavity either faces downward or is rotated at an 5–15° angle.

[IMG] https://formlabs-media.formlabs.com/filer_public/42/45/424520e9-e9ac-40a4-a5d2-04f4cc628cdd/rotate-cavity-down-preform-3-4.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/42/45/424520e9-e9ac-40a4-a5d2-04f4cc628cdd/rotate-cavity-down-preform-3-4.mp4

**Step 2: Regenerate the supports**
When there are no areas highlighted in yellow, [regenerate the supports](https://support.formlabs.com//s/article/What-Supports-Do) using the **Supports** tool.

[IMG] https://formlabs-media.formlabs.com/filer_public/a2/78/a27853bc-7a5c-4fed-9d1c-05825449ec99/regenerate-supports-preform-3-4.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/a2/78/a27853bc-7a5c-4fed-9d1c-05825449ec99/regenerate-supports-preform-3-4.mp4

> [Warning] **Tip:**
> 
> To switch the printability display for minima in PreForm, press Option-2 on macOS or Alt+2 on Windows, or click **View > Print Validation** in the menu bar, and select or deselect **Show Cups**.

