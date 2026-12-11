# Fine Tuning Formlabs LFS printers

URL: https://formlabs.com/global/support/Fine-Tuning-Formlabs-LFS-printers/
Descripción SEO: Z Axis Fine Tuning is an advanced troubleshooting feature on Formlabs LFS printers (Form 3 and Form 3L product lines). Use Z Axis Fine Tuning to correct any consistent, small-scale dimensional errors or to mitigate model adherence issues.
Tipo: support
Consultado: 2026-12-03


**Z Axis Fine Tuning** is an advanced troubleshooting feature on Formlabs LFS printers (Form 3 and Form 3L product lines). Use **Z Axis Fine Tuning** to correct any consistent, small-scale dimensional errors or to mitigate model adherence issues.

> [Warning] **Tip:**
> 
> [Adjusting the **Z-Compression Correction** value in PreForm](/global/support/Advanced-Support-Structure-Settings/#advanced-settings) corrects dimensional inaccuracy along the Z-axis for a single model.

### Correcting overcompression

[Printed prints are sometimes shorter than their intended design](/global/support/Overcompression/). This dimensional inaccuracy is referred to as Z-compression, and can be adjusted by either raising the build platform or by recalibrating the Z-axis.

> [Warning] **Note:**
> 
> Make sure that your [firmware](/global/support/Firmware-Release-Notes/#latest) and [PreForm](/global/support/PreForm-Release-Notes/#latest) versions are up to date. To check your printer’s firmware version, refer to the support article [Checking the firmware version for Formlabs SLA printers](/global/support/Checking-the-firmware-version-for-Formlabs-SLA-printers/). To update your PreForm version, refer to the FAQ article [How do I update PreForm?](/global/support/How-do-I-update-PreForm/).

**Step 1: Recalibrate the Z-axis**
Recalibrating the Z-axis may correct Z-compression by resetting the build platform’s height back to factory settings.
To recalibrate the Z-axis:

- [Update the printer’s firmware](/global/support/Firmware-Release-Notes/).
- Put on a pair of clean, nitrile gloves.
- Make sure the build platform is clean of any resin.
- Remove the resin tank from the printer.
- Ensure that the printer is not running a print job and is currently **Idle**.
- Calibrate your printer’s Z-axis.
 
- Form 3 product line: Tap the gear icon on the printer’s touchscreen. The **Settings** screen appears. Tap **Maintenance > Calibration > Calibrate Z-axis**. Follow the onscreen prompts to complete the procedure. The process may take several minutes.
- Form 3L product line: Tap the wrench icon on the printer’s touchscreen. The **Maintenance** screen appears. Tap **Calibration > Calibrate Z-axis**. Follow the onscreen prompts to complete the procedure. The process may take several minutes.

- Print small models to test the change. If the problem persists, fine tune the printer’s Z-axis.
**Step 2: Fine tune the Z-axis**
**Z Axis Fine Tuning** changes the height of the build platform above the tank’s elastic layer before the first layer adheres to the build platform. Small adjustments adding to the build platform’s height may correct Z-compression in models.

> [Warning] **Tip:**
> 
> Your PreForm settings do not change when adjusting the Z-axis.

To fine tune the Z-axis on a Formlabs LFS printer:

- [Update the printer’s firmware](/global/support/Firmware-Release-Notes/).

- Ensure that the printer is not running a print job and is currently **Idle**.

- Access the **Z Axis Fine Tuning** screen.
	

- Form 3 product line: Tap the gear icon on the printer’s touchscreen. The **Settings** screen appears. Tap **Maintenance > Calibration > Fine Tune Z-Axis**. The **Z Axis Fine Tuning** screen appears.

- Form 3L product line: Tap the wrench icon on the printer’s touchscreen. The **Maintenance** screen appears. Tap **Calibration > Fine Tune Z-Axis**. The **Z Axis Fine Tuning** screen appears.

- Tap the **+** button above **Z Offset** to raise the default position of the build platform and increase the value in increments of 50 µm. The highest available **Z Offset** value is 1000 µm.

- Start by changing the **Z Offset** value to 50 µm. Tap **Apply** to save the value and return to the **Settings** screen.

- Print small models to test the change and continue to adjust the value until models print with consistent supports and rafts.

> [Warning] **Tip:**
> 
> Adjust the build platform height in increments of 50 µm, then print small models to test the change and continue to adjust the value until models print with consistent supports and rafts.

[IMG] https://formlabs-media.formlabs.com/filer_public/35/ed/35edb261-1a10-485c-9e43-16e69e027efc/zaxis_finetuning_ui.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/35/ed/35edb261-1a10-485c-9e43-16e69e027efc/zaxis_finetuning_ui.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/42/ce/42cedc1a-9ca1-4cb6-a2d8-b86284f063a9/z-axis_finetuning_f3l.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/42/ce/42cedc1a-9ca1-4cb6-a2d8-b86284f063a9/z-axis_finetuning_f3l.png (alt: alttext)

### Correcting non-adherence

[Prints that complete but leave the build platform empty are the result of non-adherence](/global/support/Non-Adherence/). This can be corrected by either raising the build platform or by recalibrating the Z-axis.

> [Warning] **Note:**
> 
> Make sure that your [firmware](/global/support/Firmware-Release-Notes/#latest) and [PreForm](/global/support/PreForm-Release-Notes/#latest) versions are up to date. To check your printer’s firmware version, refer to the support article [Checking the firmware version for Formlabs SLA printers](/global/support/Checking-the-firmware-version-for-Formlabs-SLA-printers/). To update your PreForm version, refer to the FAQ article [How do I update PreForm?](/global/support/How-do-I-update-PreForm/).

**Step 1: Recalibrate the Z-axis**

Recalibrating the Z-axis may correct non-adherence by resetting the build platform’s height back to factory settings.

To recalibrate the Z-axis:

- [Update the printer’s firmware](/global/support/Firmware-Release-Notes/).

- Put on a pair of clean, nitrile gloves.

- Make sure the build platform is clean of any resin.

- Remove the resin tank from the printer.

- Ensure that the printer is not running a print job and is currently **Idle**.

- Calibrate your printer’s Z-axis.
	

- Form 3 product line: Tap the gear icon on the printer’s touchscreen. The **Settings** screen appears. Tap **Maintenance > Calibration > Calibrate Z-axis**. Follow the onscreen prompts to complete the procedure. The process may take several minutes.

- Form 3L product line: Tap the wrench icon on the printer’s touchscreen. The **Maintenance** screen appears. Tap **Calibration > Calibrate Z-axis**. Follow the onscreen prompts to complete the procedure. The process may take several minutes.

- Print small models to test the change. If the problem persists, fine tune the printer’s Z-axis.

**Step 2: Fine tune the Z-axis**

**Z Axis Fine Tuning** changes the height of the build platform above the tank’s elastic layer before the first layer adheres to the build platform. Small adjustments lowering the build platform’s height may correct non-adherence in models.

> [Warning] **Tip:**
> 
> When adjusting the Z-axis your PreForm settings do not change.

To fine tune the Z-axis on a Formlabs LFS printer:

- [Update the printer’s firmware](/global/support/Firmware-Release-Notes/).

- Ensure that the printer is not running a print job and is currently **Idle**.

- Access the **Z Axis Fine Tuning** screen.
	

- Form 3 product line: Tap the gear icon on the printer’s touchscreen. The **Settings** screen appears. Tap **Maintenance > Calibration > Fine Tune Z-Axis**. The **Z Axis Fine Tuning** screen appears.

- Form 3L product line: Tap the wrench icon on the printer’s touchscreen. The **Maintenance** screen appears. Tap **Calibration > Fine Tune Z-Axis**. The **Z Axis Fine Tuning** screen appears.

- Tap the **-** button above** Z Offset** to lower the default position of the build platform and decrease the value in increments of 50 µm. The lowest available **Z Offset** value is -1000 µm.

- Start by changing the **Z Offset** value to -50 µm. Tap **Apply** to save the value and return to the **Settings** screen.

- Print small models to test the change. Continue to adjust the value until models print with consistent supports and rafts.

> [Warning] **Tip:**
> 
> Adjust the build platform height in increments of -50 µm, then print small models to test the change and continue to adjust the value until models print with consistent supports and rafts.

[IMG] https://formlabs-media.formlabs.com/filer_public/39/db/39db1d9e-dd46-4af9-a85b-6363d1941e9b/zaxis_finetuning_ui.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/39/db/39db1d9e-dd46-4af9-a85b-6363d1941e9b/zaxis_finetuning_ui.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/11/ed/11eddb2e-5bdd-465d-96a2-8178aad68d2b/z-axis_finetuning_f3l.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/11/ed/11eddb2e-5bdd-465d-96a2-8178aad68d2b/z-axis_finetuning_f3l.png (alt: alttext)

### Contacting Formlabs Support

If your parts never adhere or continue to shift location on the build platform, reset all **Z Axis Fine Tuning** settings to default values and contact [Formlabs Support](https://support.formlabs.com/s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).
To help us provide the fastest and most effective response to your issue, please provide the following information:

- Upload diagnostic logs.
 
- [On a Form 3/Form 3B](/global/support/Form-3-error-messages/#logs)
- [On a Form 3L/Form 3BL](/global/support/Form-3L-Form-3BL-error-messages/#logs)

- Serial name of the printer:
 
- [The serial name is on the back panel of the printer in the format **AdjectiveAnimal**.](/global/support/How-do-I-find-the-serial-name-of-my-product/)
- Tap the printer icon on the **Home** screen.

- Troubleshooting steps attempted:
 
- Example: “I raised the build platform to overcompression.”

- Resin formulation and lot number:
 
- The lot number is inside [the skirt of the resin cartridge](/global/support/Resin-Care/#lot-number).

- Layer thickness:
 
- Tap the queue icon on the printer’s touchscreen. The **Jobs** screen appears.

- Relevant FORM files:
 
- If available, attach FORM files of the model to the support request.

- Previous attempts to print the part and any successful prints:
 
- Example: “I printed the file part2.form three times previously. The first and second were successful. The third one failed.”
