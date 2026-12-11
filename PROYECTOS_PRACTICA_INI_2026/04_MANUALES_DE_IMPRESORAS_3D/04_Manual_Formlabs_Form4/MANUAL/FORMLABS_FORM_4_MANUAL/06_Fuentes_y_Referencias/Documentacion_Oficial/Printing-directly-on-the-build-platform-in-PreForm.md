# Printing directly on the build platform in PreForm

URL: https://formlabs.com/global/support/Printing-directly-on-the-build-platform-in-PreForm/
Descripción SEO: Select a face to act as the base and place it directly on the build platform. If the model is not self-supporting, add supports to a model that is already placed on the build platform.
Tipo: support
Consultado: 2026-12-03


There are several reasons why you might want to print a part directly on the build platform, without a raft. For example, if a model contains no [unsupported minima](https://support.formlabs.com//s/article/Reducing-unsupported-minima-in-PreForm), then it is self-supporting and can be placed directly on the build platform.

> [Warning] **Note:**
> 
> Formlabs sells build platforms with flexible print surfaces, such as the Form 3 Build Platform 2, Form 3L Build Platform 2L, Form 4 Flex Build Platform, and Form 4L Flex Build Platform that streamline removing printed parts.

### When to print directly on the build platform

Take the following considerations into account when printing directly on the build platform:

**Choose a flat surface of the model to function as a base**

When printing directly on the build platform, choose a flat surface of the model to function as a base during printing. Ensure that the chosen flat region of the model has a surface area sufficient to resist the forces experienced by the part during the printer’s peel process. Experiment with different flat surfaces of each model to determine the best area to function as a base.

**Vertical compression and Z-axis dimensional accuracy**

Formlabs printers compress the first several layers of every print to ensure adhesion to the build platform. This compression shrinks the vertical height of a print’s early layers. When printing with a PreForm-generated raft and supports, the compression does not affect the part’s dimensional accuracy because the compression only affects the generated raft and supports. When printing a model directly on the build platform, expect each model to be approximately 0.1 mm shorter than designed along the Z-axis in the model’s first layers. The exact compressed height varies between printers and build platforms.

**Early layer merging**

PreForm automatically revises the first 0.75 mm of all on-build-platform prints to increase adhesion. Early layer merging combines and extrudes the shapes—the perimeter and fill area—of all layers contained in the first 0.75 mm to ensure that printed parts have a completely flat surface in contact with the build platform. [Slide the Slicer tool through the early layers](https://support.formlabs.com//s/article/Inspecting-layers-with-the-Slicer-tool-in-PreForm) to view the uniform, combined geometry.

**Model compatibility**

The **On Build Platform** feature works best for model geometries with at least one flat surface that can face directly parallel to the build platform. Shapes without any flat areas, such as spheres or organic shapes, are not recommended for the **On Build Platform** feature because these geometries will print with slightly flattened base layers due to early layer merging and compression.

**Part removal**

Take special care when removing parts printed with the **On Build Platform** feature, especially when there are no printed features for the removal tool to easily separate the part from the build platform. The flush cutters may chip the part. Separate the part from the build platform at the face that is least critical for the part's application or aesthetics.

> [Warning] **Tip:**
> 
> Use a build platform with a flexible print surface, such as the Form 3 Build Platform 2, Form 3L Build Platform 2L, Form 4 Flex Build Platform, or Form 4L Flex Build Platform to streamline part removal.

### Placing a model directly on the build platform

To reduce post-processing effort by printing directly on the build platform:

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Orientation**. A dialog box opens.
- Click **Select Base…**. The pointer becomes an orange arrow.
- Click on a flat surface of the model to become the base. The model reorients.
- Click **Done**. The window closes.
- Click the orange **Print** button when you are ready to print directly on the build platform without supports.

> [Warning] **TIP:**
> 
> Choose a flat surface [to face toward the build platform](https://support.formlabs.com//s/article/Model-Orientation#base-selection) and act as a base.

[IMG] https://formlabs-media.formlabs.com/filer_public/4c/ff/4cff5e2d-c91c-471a-b9bc-22769e46852a/supports-on-build-platform-preform-3-1.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/4c/ff/4cff5e2d-c91c-471a-b9bc-22769e46852a/supports-on-build-platform-preform-3-1.mp4

### Adding supports to a model that’s directly on the build platform

Choosing to print without a raft doesn’t mean you have to print without supports. To add supports to a model that is already directly on the build platform:

- Select the model in PreForm. Manipulators are overlaid on the model.
- Click **Supports**. A dialog box opens.
- Click **Support Structure**. The panel expands.
- Scroll to the **Raft** section.
- Click the **Raft Type** dropdown and select **None**.
- Click **Auto-Generate Selected**. Supports are added to the selected model.

[IMG] https://formlabs-media.formlabs.com/filer_public/bc/5c/bc5c0e59-574f-48bb-9184-631919f01fd4/on-build-platform-supports-preform-3-51.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/bc/5c/bc5c0e59-574f-48bb-9184-631919f01fd4/on-build-platform-supports-preform-3-51.mp4


