# Fine tuning (Form 4 and Form 4L generation)

URL: https://formlabs.com/global/support/Fine-tuning-Form-4-generation/
Descripción SEO: Z-Axis Fine Tuning is an advanced troubleshooting feature on Formlabs Form 4 and Form 4L generation printers. Use Z-Axis Fine Tuning to correct any consistent, small-scale dimensional errors or to mitigate model adherence issues.
Tipo: support
Consultado: 2026-12-03


**Z-Axis Fine Tuning** is an advanced troubleshooting feature on Formlabs Form 4 and Form 4L generation printers. Use **Z-Axis Fine Tuning** to correct any consistent, small-scale dimensional errors or to mitigate model adherence issues.

> [Warning] **Tip:**
> 
> [Adjusting the **Z-Compression Correction** value in PreForm](/global/support/Advanced-Support-Structure-Settings/#advanced-settings) corrects dimensional inaccuracy along the Z-axis for a single model.

### Correcting overcompression

[Printed prints are sometimes shorter than their intended design](/global/support/Overcompression/). This dimensional inaccuracy is referred to as Z-compression and can be adjusted by either raising the build platform or by recalibrating the Z-axis.

> [Warning] **Note:**
> 
> Make sure that your [firmware](/global/support/Firmware-Release-Notes/#latest) and [PreForm](/global/support/PreForm-Release-Notes/#latest) versions are up to date. To check your printer’s firmware version, refer to the support article [Checking the firmware version for Formlabs SLA printers](/global/support/Checking-the-firmware-version-for-Formlabs-SLA-printers/). To update your PreForm version, refer to the FAQ article [How do I update PreForm?](/global/support/How-do-I-update-PreForm/).

**Fine tune the Z-axis**
**Z-Axis Fine Tuning** changes the height of the build platform above the tank’s flexible film before the first layer adheres to the build platform. Small adjustments adding to the build platform’s height may correct Z-compression in models.

> [Warning] **Tip:**
> 
> Your PreForm settings do not change when adjusting the Z-axis.

To fine tune the Z-axis on a Form 4 or Form 4L generation printer:

- [Update the printer’s firmware](/global/support/Firmware-Release-Notes/).
- Ensure that the printer is not running a print job and is currently **Idle**.
- Tap the gear icon on the printer’s touchscreen. The **Settings** screen appears. Tap **Tools > Calibration > Z-Axis Fine Tune**.
- Tap the **˄** button above **Z Offset** to raise the default position of the build platform and increase the value in increments of 50 µm. The highest available **Z Offset** value is 1000 µm.
- Depending on your printer’s firmware version, the value may be displayed as an integer or with multiple decimal places.

- Start by changing the **Z Offset** value to 50 µm. Tap **Apply** to save the value and return to the **Settings** screen.
- Print small models to test the change and continue to adjust the value until models print with consistent supports and rafts.

> [Warning] **Tip:**
> 
> Adjust the build platform height in increments of 50 µm, then print small models to test the change and continue to adjust the value until models print with consistent supports and rafts.

> [Warning] **Note:**
> 
> Using the [**Align build platform** calibration tool](/global/support/Adjusting-build-platform-parallelism-Form-4-generation/) resets the **Z Offset value** to 0 µm.

[IMG] https://formlabs-media.formlabs.com/filer_public/f5/0d/f50d53dc-503c-4435-92c7-ccffc9da0ecf/z-axis-fine-tune_manipulate-pos.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/f5/0d/f50d53dc-503c-4435-92c7-ccffc9da0ecf/z-axis-fine-tune_manipulate-pos.png (alt: alttext)

### Correcting non-adherence

[Prints that run without an error but leave the build platform empty are examples of non-adherence](/global/support/Non-Adherence/). This can be corrected by either lowering the build platform or by recalibrating the Z-axis.

> [Warning] **Note:**
> 
> Make sure that your [firmware](/global/support/Firmware-Release-Notes/#latest) and [PreForm](/global/support/PreForm-Release-Notes/#latest) versions are up to date. To check your printer’s firmware version, refer to the support article [Checking the firmware version for Formlabs SLA printers](/global/support/Checking-the-firmware-version-for-Formlabs-SLA-printers/). To update your PreForm version, refer to the FAQ article [How do I update PreForm?](/global/support/How-do-I-update-PreForm/).

**Fine tune the Z-axis**
**Z-Axis Fine Tuning** changes the height of the build platform above the tank’s flexible film before the first layer adheres to the build platform. Small adjustments lowering the build platform’s height may correct non-adherence in models.

> [Warning] **Tip:**
> 
>  When adjusting the Z-axis your PreForm settings do not change.

To fine tune the Z-axis on a Form 4 generation printer:

- [Update the printer’s firmware](/global/support/Firmware-Release-Notes/).
- Ensure that the printer is not running a print job and is currently **Idle**.
- Tap the gear icon on the printer’s touchscreen. The **Settings** screen appears. Tap **Tools > Calibration > Z-Axis Fine Tune**. 
- Tap the **˅** button above **Z Offset** to lower the default position of the build platform and decrease the value in increments of 50 µm. The lowest available Z Offset value is -1000 µm. 
- Depending on your printer’s firmware version, the value may be displayed as an integer or with multiple decimal places.

- Start by changing the **Z Offset** value to -50 µm. Tap **Apply** to save the value and return to the **Settings** screen. 
- Print small models to test the change. Continue to adjust the value until models print with consistent supports and rafts.

> [Warning] **Tip:**
> 
> Adjust the build platform height in increments of -50 µm, then print small models to test the change and continue to adjust the value until models print with consistent supports and rafts.

> [Warning] **Note:**
> 
> Using the [**Align build platform** calibration tool](/global/support/Adjusting-build-platform-parallelism-Form-4-generation/) resets the **Z Offset value** to 0 µm.

[IMG] https://formlabs-media.formlabs.com/filer_public/30/2e/302e3a8f-c50a-466f-8b2a-a833be9e3dc6/z-axis-fine-tune_manipulate-negative.png (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/30/2e/302e3a8f-c50a-466f-8b2a-a833be9e3dc6/z-axis-fine-tune_manipulate-negative.png (alt: alttext)

### Contacting Formlabs Support

If your parts never adhere or continue to shift location on the build platform, reset all **Z-Axis Fine Tuning** settings to default values and contact [Formlabs Support](https://support.formlabs.com/s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/). 
To help us provide the fastest and most effective response to your issue, please provide the following information: 

- [Upload diagnostic logs](/global/support/Form-4-generation-error-messages/#logs).
- Serial name of the printer:
 
- The serial name is on the back panel of the printer in the format **Form4-AdjectiveAnimal**.
 
- Tap the printer icon on the **Home** screen.

- Troubleshooting steps attempted:
 
- Example: “I raised the build platform to overcompression.”

- Resin formulation and lot number:
 
- The lot number is inside [the skirt of the resin cartridge](/global/support/Resin-Care/#lot-number).

- Layer thickness:
 
- Tap the queue icon on the printer’s touchscreen. The **Jobs** screen appears. 

- Relevant FORM files:
 
- If available, attach FORM files of the model to the support request.

- 
 Previous attempts to print the part and any successful prints:
 
- Example: “I printed the file part2.form three times previously. The first and second were successful. The third one failed.”
