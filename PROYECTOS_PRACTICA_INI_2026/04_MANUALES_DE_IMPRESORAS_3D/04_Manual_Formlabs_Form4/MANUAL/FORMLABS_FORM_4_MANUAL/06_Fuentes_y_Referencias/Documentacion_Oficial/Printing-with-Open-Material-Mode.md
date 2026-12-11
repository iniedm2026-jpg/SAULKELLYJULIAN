# Printing with Open Material Mode (SLA)

URL: https://formlabs.com/global/support/Printing-with-Open-Material-Mode/
Descripción SEO: With Open Material Mode, print with any type of 405 nm photopolymer resin on Formlabs SLA printers. Follow the steps in this article to print with Open Material Mode on your Form 3, Form 3L, or Form 4 generation printer.
Tipo: support
Consultado: 2026-12-03


With Open Material Mode, you can print with any type of 405 nm photopolymer resin on Formlabs SLA printers. Open Material Mode is available for a one-time lifetime fee per printer.
Follow the steps in this article to print with Open Material Mode on your Formlabs SLA printer.

### Requirements

- A printer with [Open Material Mode activated](/global/support/Setting-up-Open-Material-Mode/)

- Form 3 generation: [version 2.5.0 and later](/global/support/Firmware-Release-Notes/#form3b)

- Form 3L generation: [version 2.5.0 and later](/global/support/Firmware-Release-Notes/#form3bl)

- Form 4 generation: [version 1.6.0 and later](/global/support/Firmware-Release-Notes/#form4b)

- Form 4L generation: [version 1.10.0 and later](/global/support/Firmware-Release-Notes/#form4bl)

- Form Studio 1: [version 1.0.0 and later](/global/support/Firmware-Release-Notes/#11070547)

- The latest version of PreForm installed
	

- Form 3 generation: [version 3.37.1 and later](/global/support/PreForm-Release-Notes/)

- Form 3L generation: [version 3.37.1 and later](/global/support/PreForm-Release-Notes/)

- Form 4 generation: [version 3.38.1 and later](/global/support/PreForm-Release-Notes/)

- Form 4L generation: [version 3.41.0 and later](/global/support/PreForm-Release-Notes/)

- Form Studio 1: [version 3.64.0 and later](/global/support/PreForm-Release-Notes/)

> [Warning] **Note:**
> 
> Open Material Mode jobs can only be set up in the Standard Workspace.

### Creating a print setting to use with Open Material Mode

To print with Open Material Mode, you first need to create a print setting using the PreForm [Print Settings Editor](/global/support/Using-the-Print-Settings-Editor/):

- Open PreForm.
- Click **Edit > Print Settings Editor**. The **Print Settings Editor** window appears, showing a list of the existing custom print settings.
- Click **New Print Setting**. A list of Formlabs print settings appears.
- Select your printer type in the printer type filter dropdown.

[IMG] https://formlabs-media.formlabs.com/filer_public/08/c6/08c6aefd-5f4f-4e3d-8c56-953399067475/pse-printer-filter-f3.png (alt: Printer filter in the PreForm Print Settings Editor)

[IMG] https://formlabs-media.formlabs.com/filer_public/08/c6/08c6aefd-5f4f-4e3d-8c56-953399067475/pse-printer-filter-f3.png (alt: Printer filter in the PreForm Print Settings Editor)

- Pick a Formlabs material that has the closest properties to the resin you want to print with. A list of validated print settings for that Formlabs material appears.
	
		
- **Form Studio 1 only: **Select **Open Material** to see print settings that can be adapted for third-party materials or Formlabs materials that do not have native print settings for the Form Studio 1.

[IMG] https://formlabs-media.formlabs.com/filer_public/37/7c/377c0ac4-673c-40f3-8195-b15f4486a7bd/pse-materials-filter-f3.png (alt: Material filter in the PreForm Print Settings Editor)

[IMG] https://formlabs-media.formlabs.com/filer_public/37/7c/377c0ac4-673c-40f3-8195-b15f4486a7bd/pse-materials-filter-f3.png (alt: Material filter in the PreForm Print Settings Editor)

- Select a print setting. Click **Copy & Edit Selected**. A screen appears with the new print setting.

[IMG] https://formlabs-media.formlabs.com/filer_public/4a/f2/4af2e9ef-d430-4ec8-bd64-0a8b9d747719/pse-create-custom.png (alt: Creating a custom print setting in the PreForm Print Settings Editor)

[IMG] https://formlabs-media.formlabs.com/filer_public/4a/f2/4af2e9ef-d430-4ec8-bd64-0a8b9d747719/pse-create-custom.png (alt: Creating a custom print setting in the PreForm Print Settings Editor)

- Toggle **Open Material** to **ON**. The toggle turns blue.
	
		
- **Form Studio 1 only:** This toggle is not available for Form Studio 1 print settings. Copy and edit an **Open Material** print setting, as described above.

[IMG] https://formlabs-media.formlabs.com/filer_public/53/bf/53bf6794-a9dd-4f3a-8ca2-5ae686784426/pse-open-material-toggle.png (alt: The Open Material toggle in the PreForm Print Settings Editor)

[IMG] https://formlabs-media.formlabs.com/filer_public/53/bf/53bf6794-a9dd-4f3a-8ca2-5ae686784426/pse-open-material-toggle.png (alt: The Open Material toggle in the PreForm Print Settings Editor)

- Edit any [other parameters](/global/support/Using-the-Print-Settings-Editor/#available-parameters) you want to modify.
- Give the setting a custom name, edit [print parameters](), and then click **Save**. Your custom print setting is saved and the **My Settings** list appears.
The print setting is now available to set up jobs using any 405 nm photopolymer resin.

### Setting up a print with a custom print setting

After you have created a custom Open Material print setting, you can use it to slice and send jobs to a printer with Open Material Mode activated.

- If the **Print Settings Editor** window is still open, click **X** to close it. The main PreForm workspace appears.
- In the **Job Setup** panel, click **Edit Job Setup**. The **Job Setup** screen appears.
- Select or add a printer that has Open Material Mode activated. A blue ribbon next to the printer serial name indicates that the capability has been activated.

[IMG] https://formlabs-media.formlabs.com/filer_public/65/b3/65b33541-fbfa-46a6-b7e8-ebdadfa215f7/preform-f3-oml-icon.png (alt: Selecting a printer in PreForm with the Open Material License)

[IMG] https://formlabs-media.formlabs.com/filer_public/65/b3/65b33541-fbfa-46a6-b7e8-ebdadfa215f7/preform-f3-oml-icon.png (alt: Selecting a printer in PreForm with the Open Material License)

- Scroll down to the **Choose Material** section. Select **Open Material**.

[IMG] https://formlabs-media.formlabs.com/filer_public/13/a8/13a8a1f2-4118-489a-80fa-d2dcfe8177a8/preform-oml-custom-material.jpg (alt: Selecting an Open Material in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/13/a8/13a8a1f2-4118-489a-80fa-d2dcfe8177a8/preform-oml-custom-material.jpg (alt: Selecting an Open Material in PreForm)

- Scroll down to the **Choose Print Settings** section. Select the print setting you created earlier.

[IMG] https://formlabs-media.formlabs.com/filer_public/7b/9f/7b9f6642-92d9-447c-ad0f-4ece5fdea83e/preform-oml-custom-setting.jpg (alt: Selecting a print setting for an Open Material in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/7b/9f/7b9f6642-92d9-447c-ad0f-4ece5fdea83e/preform-oml-custom-setting.jpg (alt: Selecting a print setting for an Open Material in PreForm)

- Click **Apply**. The main PreForm workspace reappears.
- In the **Job Setup** card, confirm that the resin has been set to **Open Material V1** and your custom print setting has been selected.

[IMG] https://formlabs-media.formlabs.com/filer_public/0e/e5/0ee50bd8-6e0e-4ea4-b5c2-62c7a5deee5b/preform-job-setup-oml-setting.png (alt: PreForm Job Setup card showing an Open Material selected)

[IMG] https://formlabs-media.formlabs.com/filer_public/0e/e5/0ee50bd8-6e0e-4ea4-b5c2-62c7a5deee5b/preform-job-setup-oml-setting.png (alt: PreForm Job Setup card showing an Open Material selected)

- Set up your job and [upload it to your printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/), as you would with a Formlabs print setting.

### Setting up your printer to print with Open Material Mode

Insert a new resin tank and manually pour in the resin you want to print with. When printing with a job with Open Material Mode, automatic resin dispensing is disabled.

> [Warning] **Note:**
> 
> Use a dedicated tank for printing with Open Material Mode. The printer automatically programs the tank for use with open materials.

### Printer behavior with Open Material Mode

When printing with Open Material Mode, the printer behaves differently than when printing with a Formlabs resin. Here are some things to keep in mind:

- The printer will not automatically dispense resin from the cartridge. [Manually pour resin into the tank before starting a print](/global/support/Priming-and-inserting-a-resin-tank-for-the-first-time/). Pour at least enough resin to cover the tank film.

	

- Form 3 generation: For best results, pour roughly 285 mL of resin into the tank.

- Form 3L generation: For best results, pour roughly a liter of resin into the tank.

- Form 4 generation: Form 4 resin tanks have minimum and maximum fill lines printed on the tank. For best results, when manually filling the resin tank, do not exceed the height of the maximum fill line.

- Form 4L generation: For best results, pour roughly a liter of resin into the tank.

- Form Studio 1: Form Studio 1 resin tanks have minimum and maximum fill lines printed on the tank. For best results, when manually filling the resin tank, do not exceed the height of the maximum fill line.

- The printer will not detect the resin level in the tank automatically and will not warn you if the resin is too low or if the [tank is overfilled](/global/support/Priming-and-inserting-a-resin-tank-for-the-first-time/). Monitor the resin level in the tank during the print and manually refill the tank as needed.
	

- If the resin tank runs dry, your print will fail. Make sure there is enough resin in the tank to recoat the resin tank film after each layer. This recoating also depends on the viscosity of the resin as well as various Print Settings Editor parameters, including printing temperature, mixer behavior and wait times between print phases.

- Normally, Formlabs SLA printers warn you about resin tank and resin cartridge mismatches to avoid dispensing [incorrect resin](/global/support/Form-3L-Form-3BL-error-messages/#tank-and-cartridge). For jobs set up with Open Material Mode, this check is disabled. If you’re printing with different resins in different tanks, mark them appropriately to avoid mixing resins.

- The printer will not provide automatic tank lifetime warnings for tanks used with non-Formlabs resins.

### Tips for printing with Open Material Mode

Printer and consumable performance may also change depending on the third-party resin you are using.
Depending on the non-Formlabs resin you are printing with, the tank lifetime may be shortened. Performance may degrade significantly and lead to tank failures and damage to your printer. You are responsible for monitoring lifetime and performance of the resin tank.
Formlabs SLA printers heat resin while preparing for a print. For non-Formlabs resins, this may lead to evaporation of volatile components. Ensure appropriate ventilation when printing with third-party resins.
