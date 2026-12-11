# Fit Tuning (Form 4 and Form 4L generation)

URL: https://formlabs.com/global/support/Fit-Tuning-Form-4-and-Form-4L-generation/
Descripción SEO: Formlabs 3D printers are designed with accuracy in mind. For applications that require high accuracy, Fit Tuning allows users to further dial in the precise dimensional fit demanded by their use case.
Tipo: support
Consultado: 2026-12-03


For applications that require high accuracy, Fit Tuning allows users to further dial in the precise dimensional fit demanded by their use case.
Optimize dimensional fit and refine the accuracy of printed parts on Form 4 and Form 4L generation printers with configurable settings. Increasing or decreasing this value can compensate for horizontal expansion during the printing process to customize the fit of dental restorative dies and other end-use parts.
Every printer requires individual testing. Fit Tuning values for one printer may not work on a different printer.

### Required supplies

Estimated time: 15 minutes

	
- Nitrile gloves
	
- Fit Tuning test block
	
- 6 mm ball bearing, G100 or finer (to be purchased)

### Printing the test file

> [Warning] **Note:**
> 
> This feature is only available with the latest firmware and PreForm versions. Ensure your Form 4 or Form 4L generation printer is using firmware version 1.10.0 or later, and that your computer is running the latest version of PreForm.

- [Update to the latest firmware](/global/support/Firmware-Release-Notes/) (1.10.0 or later) on the printer you wish to test.
- [Download the latest PreForm](/global/support/PreForm-Release-Notes/) version on your computer.
- [Download the test file](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Form%204/Troubleshooting%20the%20Form%204/Fit%20Tuning/fit_tuning_block_smaller.stl) to a computer.
- Open the recently downloaded file in PreForm. For best results, do not reposition the model from its default placement in the center of the build platform.
- Select the printer, resin, and layer thickness you wish to adjust with Fit Tuning.

[IMG] https://formlabs-media.formlabs.com/filer_public/3f/ef/3fef14af-ac46-46c2-91a3-eca797ab7c58/f4-fit-tuning-model-preform.jpg (alt: Fit tuning test block in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/3f/ef/3fef14af-ac46-46c2-91a3-eca797ab7c58/f4-fit-tuning-model-preform.jpg (alt: Fit tuning test block in PreForm)

- Insert a resin tank and resin cartridge into the printer that match the resin type you want to tune.
- If your printer is ready to print, click the orange **Print Now** button to send the job to the printer. Otherwise, click **Upload to Queue** and start the print job on the printer’s touchscreen.

### Post-processing the printed part

> [Warning] **Note:**
> 
> Use the same washing and curing methods as your usual workflow for consistent results. Unwashed resin residue on the printed test file will affect the outcome of Fit Tuning.

- Remove the part from the build platform.
- Thoroughly [wash the test print](/global/support/Form-Wash-Time-Settings/).
- Use compressed air to remove any remaining solvent residue.
- Allow the part to fully dry before post-curing.
- [Post-cure the parts](/global/support/Form-Cure-Time-and-Temperature-Settings/) with the recommended settings for your selected resin.
- After post-curing, allow the part to cool down to ambient temperature prior to moving to next steps.

### Running the Fit Tuning test

The Fit Tuning test consists of the printed part and a 6 mm ball bearing (G100 or finer). Insert the ball bearing into increasingly tighter holes in the block until you find the desired fit.

**Step 1: Understand the model**

Depending on the printer, the test can result in a value of **+20**, **+10**, **0**, **-10**, or **-20**. The starting position, labeled **+20**, has the loosest fit. Each hole gets tighter as you move from +**20** towards **-20**.

[IMG] https://formlabs-media.formlabs.com/filer_public/8c/83/8c83d53b-f220-40c9-a008-4d3be410ec2c/f4-fit-tuning-test-block.png (alt: Fit tuning test block in PreForm.)

[IMG] https://formlabs-media.formlabs.com/filer_public/8c/83/8c83d53b-f220-40c9-a008-4d3be410ec2c/f4-fit-tuning-test-block.png (alt: Fit tuning test block in PreForm.)

**Step 2: Test the fit**

Insert the 6 mm ball bearing into the slot labeled **+20**. Attempt to remove the ball bearing from the block. If the fitment is loose and the ball bearing is easily ejected, insert the ball bearing into the next slot.

**Step 3: Judge the fit**

Test the ball in each slot, moving from the least tight to the tightest, until the ball fits securely into a slot.

	
- If the ball bearing falls into a slot easily or can be pushed into place with a mild amount of friction, the fit is valid.
	
- If you need to apply constant pressure to push the ball bearing into the slot or the ball bearing does not fit in the slot, try a different slot.

**Step 4: Review the results**

Once you have inserted the ball bearing into a slot position that meets fitment criteria, the number displayed on the side of the test block is that printer's Fit Tuning value.

### Adjusting the test print

It may be necessary to adjust the Fit Tuning test print if the ball bearing fits too easily or if it will not fit in any slots.

- If the ball bearing fits easily in all the slots, set the Fit Tuning to **-30**.
- Print the Fit Tuning test block with the new values and repeat testing.
- When you find a valid fit, the final Fit Tuning value you input will be the sum of the values from the two tests.

Example:

The ball bearing fits into the -10 slot on the -30 test, so the correct fit tuning value is -30 + -10 = **-40**.

- If the ball bearing does not fit in any slots, correct the printer to **+30**.
- Print the Fit Tuning test block with the new values and test further.
- When you find a valid fit, the final Fit Tuning value you input will be the sum of the values from the two tests.

Example:

The ball bearing fits into the +10 slot on the +30 test, so the correct fit tuning value is 30 + 10 = **+40**.

### Applying the new settings

Apply the result from the test to the printer that was used to print the test block. Every printer and material requires individual testing.

- On the printer’s touchscreen, tap the gear icon. The **Settings** screen appears.
- Tap **Tools > Calibration > Fit Tuning**. The **Fit Tuning** menu opens.

- Tap **Calibrate a new material**. Select the resin and material version, if applicable, used for the Fit Tuning test

[IMG] https://formlabs-media.formlabs.com/filer_public/ef/56/ef5621f7-2c68-4a42-9db5-eef5031b4a41/f4-fit-tuning-test-calibrate-new-material.png (alt: Fit Tuning test Calibrate a new material screen.)

[IMG] https://formlabs-media.formlabs.com/filer_public/ef/56/ef5621f7-2c68-4a42-9db5-eef5031b4a41/f4-fit-tuning-test-calibrate-new-material.png (alt: Fit Tuning test Calibrate a new material screen.)

- Enter the layer thickness used to print the test block.

[IMG] https://formlabs-media.formlabs.com/filer_public/9e/c0/9ec0d4e9-982f-4460-9d81-dcbdc9e71541/f4-fit-tuning-test-enter-layer-height.png (alt: Enter the layer thickness.)

[IMG] https://formlabs-media.formlabs.com/filer_public/9e/c0/9ec0d4e9-982f-4460-9d81-dcbdc9e71541/f4-fit-tuning-test-enter-layer-height.png (alt: Enter the layer thickness.)

- Enter the result from the printed test file, then tap the check mark. A confirmation screen appears.

[IMG] https://formlabs-media.formlabs.com/filer_public/4e/e9/4ee9d774-d650-4d73-9fb5-c24b42e71575/f4-fit-tuning-test-enter-measured-offset.png (alt: Enter the measured offset.)

[IMG] https://formlabs-media.formlabs.com/filer_public/4e/e9/4ee9d774-d650-4d73-9fb5-c24b42e71575/f4-fit-tuning-test-enter-measured-offset.png (alt: Enter the measured offset.)

- Tap **Confirm**. The value is saved and will be applied to all future prints with the selected material and layer thickness on the printer.

[IMG] https://formlabs-media.formlabs.com/filer_public/18/b3/18b39f06-f5d6-4df3-b88b-91b3cce5f81f/f4-fit-tuning-test-screen.png (alt: Fit tuning test screen.)

[IMG] https://formlabs-media.formlabs.com/filer_public/18/b3/18b39f06-f5d6-4df3-b88b-91b3cce5f81f/f4-fit-tuning-test-screen.png (alt: Fit tuning test screen.)

> [Warning] **Note:**
> 
> Previous jobs in the same material as the test print are not affected by the new Fit Tuning values. Reupload the print jobs after adjusting the Fit Tuning value for the changes to take effect.

- Run a test print. Inspect the finished part to ensure improved dimensional accuracy.
If you experience trouble with the procedure or unexpected test results, contact [Formlabs Support](/global/support/Calibrating-the-printer-accelerometer-Form-4-generation/) or your [authorized reseller](https://formlabs.com/global/company/partners/).
**Editing previous Fit Tuning configurations**
To edit a previously-applied Fit Tuning measurement:

- Tap **Settings > Tools > Calibration > Fit Tuning**. A list of stored **Fit Tuning** settings appears.
- Tap the setting you want to edit. A confirmation screen appears.
- If the stored setting is incorrect and you need to run a new Fit Tuning test, tap **Reset**. The printer resets the stored value.
- Run and evaluate the Fit Tuning test as normal.
- If you need to update the stored Fit Tuning setting without running a new test, tap **Edit**, then input and save the new value.

[IMG] https://formlabs-media.formlabs.com/filer_public/6c/6c/6c6cc588-c736-4584-87f7-d6807750efc5/f4-fit-tuning-test-edit-test-values.png (alt: Edit test values)

[IMG] https://formlabs-media.formlabs.com/filer_public/6c/6c/6c6cc588-c736-4584-87f7-d6807750efc5/f4-fit-tuning-test-edit-test-values.png (alt: Edit test values)
