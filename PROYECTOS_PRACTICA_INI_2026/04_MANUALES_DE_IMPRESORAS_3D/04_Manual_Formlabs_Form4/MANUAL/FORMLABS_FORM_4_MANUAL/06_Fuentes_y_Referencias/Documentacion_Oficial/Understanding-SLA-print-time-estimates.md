# Understanding SLA print time estimates

URL: https://formlabs.com/global/support/Understanding-SLA-print-time-estimates/
Descripción SEO: PreForm provides print time estimates as part of job preparation to help you improve scheduling jobs and manage workflows. Print times are calculated by evaluating various factors such as printer type, part geometry and volume, material type, layer thickness, and print settings. PreForm offers two types of print times: estimated print times and calculated print times.
Tipo: support
Consultado: 2026-12-03


PreForm provides print time estimates as part of job preparation to help you improve scheduling jobs and manage workflows. Print times are calculated by evaluating various factors such as printer type, part geometry and volume, material type, layer thickness, and print settings. PreForm offers two types of print times: estimated print times and calculated print times.
Both estimated and calculated print times are intended to help you plan and optimize your workflow. They can still be inaccurate due to outside factors like printer issues.

> [Warning] **Note:**
> 
> PreForm print time estimates are intended for use with Formlabs resins. Estimates for prints set up using [Open Material Mode](/global/support/Printing-with-Open-Material-Mode/) are likely to be inaccurate.

### Estimated print times

Estimated print times are rough estimates provided each time your model is adjusted in PreForm. These print times are intended to estimate how long a job will take to print while you prepare the job. Different part layouts, orientations, and support settings affect print times. To help reduce print time, refer to [Model orientation best practices for SLA printing](/global/support/Model-Orientation/).

> [Warning] **Note:**
> 
> - Print time estimates are displayed in PreForm as **Time Estimate** and have a **~** preceding the estimated time value.
> - On some computers, automatic print time estimate updates for large print jobs can cause the interface to lag. To disable automatic updates, open the **Preferences** menu and deselect **Always update the Time Estimate while editing**.
>  
> - Windows: In the menu bar, click **File > Settings > Preferences**.
> - MacOS: In the menu bar, click **PreForm > Preferences**.

### Calculated print times

Calculated print times are more precise than estimated print times. Because they are slower and more resource-intensive to determine than estimated print times, they must be manually initiated.
Initiate the calculated print time by clicking **Time Estimate** on the right hand side of PreForm. The calculated print time in PreForm is displayed as **Print Time**. The calculated print time is also visible on the printer’s touchscreen after the job upload is complete.

[IMG] https://formlabs-media.formlabs.com/filer_public/a4/df/a4df167b-9f1b-4270-b4fb-9eadb2e3a214/calcprinttimepf_3480.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/a4/df/a4df167b-9f1b-4270-b4fb-9eadb2e3a214/calcprinttimepf_3480.mp4

Both estimated and calculated print times are based on the amount of time it takes for the printer to complete all of the layers in a given job, but do not include the time it takes to prepare the printer for printing, also called preprint.

> [Warning] **Note:**
> 
> SLA print times in PreForm versions prior to 3.27.0 include a preprint estimate. Preprint estimates in previous versions can vary, but remained consistent at ~20 minutes between PreForm versions 3.24.0 and 3.26.2.

### What is preprint?

Preprint is a series of actions the printer takes to prepare for printing. These actions include preparing the resin tank, heating up the printer, checking the build platform for debris, and checking the printer’s optics system.
Depending on the previous state of the printer, these actions may take more or less time to be completed. For example, if a print has just finished and the resin tank was not changed, the next print can start with reduced heating and filling time. Formlabs recommends using the same resin tank for consecutive prints to help reduce or eliminate tank filling times.

### Preheating

Formlabs SLA printers can reduce preprint time by automatically starting the heating process.
**Form 4 and Form 4L generation printers**
The printer can automatically start heating the resin in the resin tank when you upload a print job. This reduces the total time required for the print. The printer displays Preheating in the top-right corner of the touchscreen when this is happening. You can turn off preheating by tapping **Settings > General > Resin preheating**.
**Form 3 and Form 3L generation printers**
If predictive preheating is enabled, the printer starts to heat up when you interact with it before starting a print.
To enable predictive preheating on the Form 3 or Form 3L:

- Tap the wrench icon on the bottom left of the printer's **Home** screen. The **Settings** screen appears.
- Tap **System**. The **System** screen appears.
- Tap **Predictive Preheating**. The **Predictive Preheating** screen appears.
- Tap **Predictive Preheating** to enable or disable predictive preheating.
For safety reasons, predictive preheating times out if a print job is not started. The timeout length can be selected by tapping **Timeout** in the **Predictive Preheating **screen. You can select a time period of 15, 30, 45 minutes, or an hour.

[IMG] https://formlabs-media.formlabs.com/filer_public/35/10/35108e9a-a9f2-4685-9ac6-78c99505846e/f3_predictiveheating.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/35/10/35108e9a-a9f2-4685-9ac6-78c99505846e/f3_predictiveheating.mp4
