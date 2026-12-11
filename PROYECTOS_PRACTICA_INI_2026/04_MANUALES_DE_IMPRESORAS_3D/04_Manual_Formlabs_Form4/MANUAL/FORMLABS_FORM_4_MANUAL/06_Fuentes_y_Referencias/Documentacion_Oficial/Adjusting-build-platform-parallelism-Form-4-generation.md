# Aligning the build platform (Form 4 and Form 4L generation)

URL: https://formlabs.com/global/support/Adjusting-build-platform-parallelism-Form-4-generation/
Descripción SEO: Use the Align Build Platform calibration tool on Form 4 and Form 4L generation printers after replacing the LPU to help with model adherence issues across the build platform.
Tipo: support
Consultado: 2026-12-03


The **Align build platform** calibration tool is an advanced troubleshooting feature on Form 4 and Form 4L generation printers. Align your build platform and Light Processing Unit after replacing the LPU to help with model adherence issues across the build platform.

The Form 4 and Form 4L generation printing process requires the build platform and the LPU surface to be parallel. Deviations may result in model adherence issues and print failures. While the printer is pre-calibrated for build platform parallelism, users can calibrate individual build platforms to improve the printer’s dimensional accuracy and increase print success.

[VIDEO] https://www.youtube.com/watch?v=7V5QYi9ZWXo&t=1s

Formlabs recommends using **Align build platform** in the following situations:

- [Overcompression](/global/support/Overcompression/): A print defect in which reduced space between the build platform and resin tank causes the initial layers to be very thin. The rest of the part prints, but the initial layers are flattened and may be difficult to remove from the build platform.

- [Non-adherence](/global/support/Non-Adherence/): A print defect in which prints are either partially or completely detached from the build platform. This occurs when the initial layers of a print fail to adhere to the build platform.

- After replacing the LPU

> [Warning] **Note:**
> 
> - The **Align build platform** calibration tool helps you ensure that the build platform is completely parallel to the LPU. Minute differences between build platforms may require individual calibrations. Formlabs recommends repeating the parallelism adjustment process when changing the build platform if you are troubleshooting one of the issues listed above.
> - Running the **Align build platform** calibration tool will reset any Z offset value previously set in [Z-Axis Fine Tuning](/global/support/Fine-tuning-Form-4-generation/).

### Aligning the build platform

Tools required:

- Alignment shims (4x, located in the tool caddy)
- **Form 4 generation printers:** 4 mm hex key (mounted to the tool caddy)
- **Form 4L generation printers:** 5 mm hex key (mounted to the tool caddy)
To align the build platform:

- [Update the printer’s firmware](/global/support/Firmware-Release-Notes/).
- Ensure that the printer is not running a print job and is currently **Idle**.
- Put on a pair of clean nitrile gloves.
- Remove the build platform from the printer. 
- Clean the build platform so that it is entirely free of resin.
- Cover the resin tank with its lid.
- Remove the resin tank and mixer from the printer.
- Remove the resin cartridge from the printer.
- Close the cover.
- Tap the gear icon on the printer’s touchscreen. The **Settings** screen appears. Tap **Tools > Align build platform**.
- Retrieve four alignment shims and hex key from the tool caddy
- For Form 4 generation printers: Use the 4 mm hex key. 
- For Form 4L generation printers: Use the 5 mm hex key.

[IMG] https://formlabs-media.formlabs.com/filer_public/ef/c8/efc822eb-00ce-489c-a90f-d3c1aa847a8f/f4-tool-caddy-remove.gif (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/ef/c8/efc822eb-00ce-489c-a90f-d3c1aa847a8f/f4-tool-caddy-remove.gif (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/43/c6/43c6db90-b225-475b-99a2-9e573bd536ac/form4l-tool-caddy.jpg — Form 4L tool caddy (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/43/c6/43c6db90-b225-475b-99a2-9e573bd536ac/form4l-tool-caddy.jpg — Form 4L tool caddy (alt: alttext)

- When prompted, place the four alignment shims on the corners of the LPU. Tap **Next**.

[IMG] https://formlabs-media.formlabs.com/filer_public/e2/7f/e27f1d5b-e531-4a63-b23c-461302db542b/f4-align-bp-3.jpg (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/e2/7f/e27f1d5b-e531-4a63-b23c-461302db542b/f4-align-bp-3.jpg (alt: alttext)

- Insert a clean build platform. Make sure it is completely free of resin. The build platform will make contact with the Light Processing Unit during alignment, and any resin residue may cause contamination or damage.
- If you are using a Form 4 Flex Build Platform or Form 4L Flex Build Platform, make sure that the print surface is properly installed on the build platform body.

- Loosen the alignment screws on the build platform.
- For Form 4 generation printers: Use the 4 mm hex key to loosen the two alignment screws on the right side of the build platform. Loosen the screws for 1–2 turns until you can wiggle the build platform by hand. Do not remove the screws.
- 
For Form 4L generation printers: Use the 5 mm hex key to loosen the four alignment screws on the build platform. There are two screws on each side of the build platform.
Loosen the screws for 1–2 turns until you can wiggle the build platform by hand. Do not remove the screws.

[IMG] https://formlabs-media.formlabs.com/filer_public/7e/9f/7e9f3d80-4bac-4b14-be1a-bcf00f962dc0/f4-align-bp-7.jpg — Loosening build platform alignment screws on the Form 4 build platform. (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/7e/9f/7e9f3d80-4bac-4b14-be1a-bcf00f962dc0/f4-align-bp-7.jpg — Loosening build platform alignment screws on the Form 4 build platform. (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/9f/9f/9f9f6076-7bc3-46ae-8822-84d6af0dba00/removing-alignment-screws.jpg — Loosening build platform alignment screws on the Form 4 build platform. (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/9f/9f/9f9f6076-7bc3-46ae-8822-84d6af0dba00/removing-alignment-screws.jpg — Loosening build platform alignment screws on the Form 4 build platform. (alt: alttext)

- Close the cover. The printer lowers the build platform to lie flat on the LPU texture.
- Open the cover.
- With one hand pressing the build platform to lie completely flat on the LPU texture, use a hex key to tighten the alignment screws over two passes.
- Use the 4 mm hex key to tighten the alignment screws on Form 4 generation printers. Ensure that both screws are secure.
- Use the 5 mm hex key to tighten the alignment screws on Form 4L generation printers. Ensure that all screws are secure.

[IMG] https://formlabs-media.formlabs.com/filer_public/dc/86/dc86f596-7338-4609-86ad-b29e0a782158/f4-align-bp-9.jpg — Tightening build platform alignment screws on the Form 4L build platform. (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/dc/86/dc86f596-7338-4609-86ad-b29e0a782158/f4-align-bp-9.jpg — Tightening build platform alignment screws on the Form 4L build platform. (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/5f/66/5f662fc0-aa6d-4cf8-b52b-5bd3e906cec6/tighten-screws.jpg — Tightening build platform alignment screws on the Form 4L build platform. (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/5f/66/5f662fc0-aa6d-4cf8-b52b-5bd3e906cec6/tighten-screws.jpg — Tightening build platform alignment screws on the Form 4L build platform. (alt: alttext)

- Close the cover. The printer calibrates the Z-axis limit.
- Once the calibration is complete, return the alignment shims to the tool caddy and reinsert the resin tank, mixer, and cartridge.
- Print small models to test the change. 
- If you continue to experience print failures, contact [Formlabs Support](https://support.formlabs.com/s/contact-support) or your [authorized reseller](https://formlabs.com/global/company/partners/).
