# Designing with PreForm in mind

URL: https://formlabs.com/global/support/Design-Models-for-Printability/
Descripción SEO: Consider the model's design as a primary factor for each print's success. Follow these basic modeling guidelines to ensure good prints.
Tipo: support
Consultado: 2026-12-03


A model’s design directly influences how it prints. Understanding which features require support, the limitations of the build volume, and whether there is a risk of cupping leads to a higher print success rate.

> [Warning] **TIP:**
> 
> Review our [design specifications](https://support.formlabs.com//s/article/Design-Specs) before designing a model in your preferred 3D design package.

### Staying within the build volume

Parts that are too large to fit within the build volume can be [scaled down within PreForm](https://support.formlabs.com//s/article/Scaling-a-model-in-PreForm) at the cost of dimensional accuracy. To preserve dimensions and scale ratios, consider designing large parts in multiple sections that can be assembled after printing.
The maximum build volume for Formlabs printers are:

- 4.9 × 4.9 × 6.5 in (125 × 125 × 165 mm) for the Form 1+.
- 5.7 × 5.7 × 6.9 in (145 × 145 × 175 mm) for the Form 2.
- 5.7 × 5.7 × 7.6 in (145 × 145 × 193 mm) for the Form 3.
- 5.7 × 5.7 × 7.6 in (145 × 145 × 193 mm) for the Form 3B.
- 13.2 × 7.9 × 12.6 in (335 × 200 × 320 mm) for the Form 3L.
- 13.2 × 7.9 × 12.6 in (335 × 200 × 320 mm) for the Form 3BL.
- 6.5 × 6.5 × 11.8 in (165 × 165 × 300 mm) for the Fuse 1.

> [Warning] **TIP:**
> 
> Larger parts can be resized within PreForm. To maintain dimensional accuracy, consider designing them in multiple sections that can be assembled after printing.

[IMG] https://formlabs-media.formlabs.com/filer_public/73/6d/736d0458-e700-446a-be7c-f8f45bd1b347/multiple-models-on-platform-preform-3-0.png

[IMG] https://formlabs-media.formlabs.com/filer_public/73/6d/736d0458-e700-446a-be7c-f8f45bd1b347/multiple-models-on-platform-preform-3-0.png

### Overcoming challenges with hollow models

Printing a model as a hollow object conserves resin and decreases print time, but it can also be a functional requirement. The challenge a fully enclosed cavity presents is that air becomes trapped while printing. The resulting [suction cup](https://support.formlabs.com//s/article/Preventing-suction-cups-in-PreForm) may jam the printer’s motors and prevent the build platform from raising to continue to the next layer.
Design drainage holes in your model to allow air to escape and prevent a print failure. Place them discreetly or incorporate them into other features to preserve the aesthetic or functional appearance of the model. A second option is to design the model in two halves to be assembled after printing. The resulting seam may also affect the aesthetic, but does not create a permanent hole on the surface of the model.

> [Warning] **TIP:**
> 
> [Enable the **Show Cups** toggle](https://support.formlabs.com//s/article/Preventing-suction-cups-in-PreForms) to highlight potential cups in your model.

[IMG] https://formlabs-media.formlabs.com/filer_public/8f/44/8f44ab13-605a-497a-8323-4ceca86f5262/drainage-hole-preform-3-0.png

[IMG] https://formlabs-media.formlabs.com/filer_public/8f/44/8f44ab13-605a-497a-8323-4ceca86f5262/drainage-hole-preform-3-0.png

### Overcoming challenges with overhangs

Most models do not have smooth surfaces on all sides. They may have detailed features, recesses, peaks, and overhanging features. If the overhanging feature protrudes past the previous layer, then PreForm will highlight it and show a warning for unsupported minima.

> [Warning] **Tip:**
> 
> [Enable the **Show Minima** toggle](https://support.formlabs.com//s/article/Reducing-unsupported-minima-in-PreForm) to highlight undersupported areas in your model.

[IMG] https://formlabs-media.formlabs.com/filer_public/ba/60/ba600cd0-96a7-448d-9162-ed8fa3afe3c9/support-overhangs-finalcopy-preform-3-0.png

[IMG] https://formlabs-media.formlabs.com/filer_public/ba/60/ba600cd0-96a7-448d-9162-ed8fa3afe3c9/support-overhangs-finalcopy-preform-3-0.png

### Choosing units of measurement

PreForm supports both millimeters and inches as units of measurement. If your model appears too small after importing it into PreForm, it's possible that the model's measurements in inches were converted into millimeters. To change the unit of measurement, click **Edit > Model Units > in**.
Most 3D design packages use millimeters as the default unit of measurement when creating a model. If your model appears too large after importing to PreForm, it's possible that the model's measurements in millimeters were converted into inches. To change the unit of measurement, click **Edit > Model Units > mm**.

[IMG] https://formlabs-media.formlabs.com/filer_public/77/74/77742751-1c5a-41da-8f18-4f19e432dfca/change-units-preform-32.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/77/74/77742751-1c5a-41da-8f18-4f19e432dfca/change-units-preform-32.mp4
