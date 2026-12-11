# Inspecting and cleaning resin tanks (Form 4 and Form 4L generation)

URL: https://formlabs.com/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/
Descripción SEO: Maintain and clean each Form 4 or Form 4L generation resin tank using Formlabs instructions to maximize tank performance and to ensure consistent, high-quality prints over a tank’s lifetime.
Tipo: support
Consultado: 2026-12-03


Maintain and clean each resin tank using Formlabs instructions to maximize tank performance and to ensure consistent, high-quality prints over a tank’s lifetime. Only use approved materials and processes to clean the resin tank and film.

[IMG] https://formlabs-media.formlabs.com/filer_public/b7/85/b785973f-926c-4e36-a216-2387a7962130/f4-resin-tank-with-mixer.png (alt: Form 4 resin tank with mixer)

[IMG] https://formlabs-media.formlabs.com/filer_public/b7/85/b785973f-926c-4e36-a216-2387a7962130/f4-resin-tank-with-mixer.png (alt: Form 4 resin tank with mixer)

[IMG] https://formlabs-media.formlabs.com/filer_public/dc/45/dc45799d-539c-4729-8be2-e245eb9435fe/f4l-tank-and-cover.png (alt: Form 4L resin tank with cover)

[IMG] https://formlabs-media.formlabs.com/filer_public/dc/45/dc45799d-539c-4729-8be2-e245eb9435fe/f4l-tank-and-cover.png (alt: Form 4L resin tank with cover)

> [Warning] **Warning:**
> 
> Resin may cause skin irritation or an allergic skin reaction. Wear gloves when handling liquid resin or resin-coated surfaces. Wash skin with plenty of soap and water.

> [Warning] **Tip:**
> 
> [Inspect the resin tank for damage and wear](/global/support/Resin-tank-damage-and-wear-Form-4-generation/) between prints and before storing the resin tank.

### Cleaning after a failed print

[VIDEO] https://youtu.be/kstuhj8g7Xw?si=tLZT4Z85-Xyc23Fg

A failed print may leave small, partially-cured pieces of resin floating in the tank or hard cured resin stuck to the film in the base of the tank. Remove debris from the tank film by hand or by printing a cleaning sheet. The cleaning sheet prints as a thin layer across the resin tank, binding cured and partially cured resin into a single piece. The cleaning sheet can then be removed from the tank along with the failed print. 
**Printing a cleaning sheet**
The cleaning sheet is a thin part that prints directly on the resin tank film and is perfect for removing print failures or hard to find debris from the resin tank. It should take approximately 2–15 seconds to print, depending on the material. All Formlabs resins have predefined cleaning sheet print durations.
With firmware 1.15.0 and later, you can also set a custom cleaning sheet printing time on a per-resin basis. This can be useful if you are printing with custom print settings or a third-party material via the Print Settings Editor and Open Material Mode. It can also help if you have had issues with the Formlabs default print times in the past and want to optimize your workflow.

[IMG] https://formlabs-media.formlabs.com/filer_public/17/51/17514bf5-3fdd-48b0-b655-37f6c3264326/f4l-print-cleaning-sheet.png (alt: Setting a custom cleaning sheet print time)

[IMG] https://formlabs-media.formlabs.com/filer_public/17/51/17514bf5-3fdd-48b0-b655-37f6c3264326/f4l-print-cleaning-sheet.png (alt: Setting a custom cleaning sheet print time)

[IMG] https://formlabs-media.formlabs.com/filer_public/85/3a/853a25cf-8994-4d11-a332-2c6e69209882/f4l-print-cleaning-sheet.png (alt: Setting a custom cleaning sheet print time)

[IMG] https://formlabs-media.formlabs.com/filer_public/85/3a/853a25cf-8994-4d11-a332-2c6e69209882/f4l-print-cleaning-sheet.png (alt: Setting a custom cleaning sheet print time)

For best results, Formlabs recommends using a cleaning sheet holder when printing a cleaning sheet.

To print the cleaning sheet holder:

- Update PreForm to the [latest version](/global/support/PreForm-Release-Notes/).

- Download the appropriate FORM file for your printer from the links below.
	

- [Form 4 cleaning sheet holders](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Form%204/Printable%20parts%20for%20Formlabs%20devices/Form%204%20cleaning%20sheet%20holders%20V4.form) (66 cleaning sheet holders)

- [Form 4L cleaning sheet holders](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Form%204/Printable%20parts%20for%20Formlabs%20devices/Form%204L%20cleaning%20sheet%20holders%20V4.form) (162 cleaning sheet holders)

- Open PreForm.

- Upload the file from your computer and start the print. Formlabs designed this part to be printed on a Formlabs SLA printer with any material. The cleaning sheet holder does not need to be printed in the same resin type.

- Wash and post-cure the cleaning sheet holders.

To begin printing the cleaning sheet:

- Check that no job is currently active and your printer is in the **Idle** status.

- Insert the tank that experienced the print failure into the printer.

- Press down on the sides of the resin tank with your thumbs and close the latches to secure the tank.

- Remove the mixer, build platform, and resin cartridge, if present.

- Tap **Maintenance > Print cleaning sheet**. The **Print cleaning sheet** screen appears.

- Place the cleaning sheet holder at the center right edge of the Light Processing Unit (LPU) with the flat side of the holder gently touching the resin tank film. Alternatively, use a clean piece of support with a raft and place it at the corner of the LPU.

[IMG] https://formlabs-media.formlabs.com/filer_public/41/8f/418f6474-6863-4e93-9092-41b0989cdd55/cleaning20sheet20holder20clip20f4.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/41/8f/418f6474-6863-4e93-9092-41b0989cdd55/cleaning20sheet20holder20clip20f4.mp4

- Optional: To enter a custom cleaning sheet printing time, tap **Edit**. Enter a print time in seconds, then tap the check mark to save and return to the previous screen.
- The maximum print time is the length of time required to reach an exposure of 5000 mJ/cm2, the same maximum exposure you can set in the Print Settings Editor.
- When printing with a custom print setting, the default print time is the same as for the Formlabs material on which you based the print setting.

- Tap **Start**. The cleaning sheet begins printing.
**Removing a completed cleaning sheet**
The cleaning sheet causes other bits of cured resin to adhere and become caught in a single part. After the cleaning sheet has finished printing, it’s time to remove all cured resin from the resin tank.
To remove the cleaning sheet from the tank:

- Ensure that the print has completed.
- Open the printer cover. Do not remove the resin tank.
- Carefully lift the cleaning sheet holder and peel the cleaning sheet from the resin tank. Take care, as the cleaning sheet drips resin. 
- Hang the cleaning sheet holder on the build platform draw bar to reduce resin waste. 
- If the cleaning sheet remains adhered to the resin tank or a cleaning sheet holder was not used, place the edge of the included plastic tank scraper flat on the bottom of the tank next to one corner of the cleaning sheet. The cleaning sheet may be difficult to see for opaque resins. The cleaning sheet prints over the Light Processing Unit (LPU) below the resin tank, so the corners of the cleaning sheet align with the corners of the LPU.
- Carefully lift the corner of the cleaning sheet with the plastic tank scraper.

> [Warning] **Tip:**
> 
> If the cured resin is not easily extractable, consider reprinting the cleaning sheet. The extra curing time creates a stronger cleaning sheet that can lift larger debris cured strongly on the film.

- Peel the cleaning sheet away from the tank film.

[IMG] https://formlabs-media.formlabs.com/filer_public/59/41/59411844-61eb-4f4c-8971-ebaaef597275/f4-removing-cleaning-sheet.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/59/41/59411844-61eb-4f4c-8971-ebaaef597275/f4-removing-cleaning-sheet.mp4

> [Warning] **Notice:**
> 
> Form 4 and Form 4L generation resin tanks contain two wear strips, which are mounted above the tank film and protect the film from the mixer. Printing and removing a cleaning sheet may detach one or both of the wear strips. [Clean the wear strips of resin](/global/support/Inspecting-and-cleaning-resin-tanks-Form-4-generation/#clean-resin-tank) and reinsert into the resin tank.

- The cleaning sheet is cured resin and can be deposited in any trash receptacle. If there is uncured resin on your cleaning sheet, roll it up with gloved hands and squeeze out the resin before disposing of it. Alternatively, place the cleaning sheet on a sunny windowsill for 24–48 hours until all resin has completely cured.

> [Warning] **Tip:**
> 
> To conserve resin, you can drain the uncured resin coating the cleaning sheet through a [filter](/global/support/Resin-Filtration/) back into the tank.

**Removing cured resin manually**

[VIDEO] https://youtu.be/0DkdNsZI6lA?si=0Wv5RMnqtkdiFuI5

Use the plastic scraper that comes with the Finish Kit or a similar tool to remove individual pieces of cured resin from the resin tank. Apply minimal force to remove the cured resin. Avoid using the corners of the tool to dig under the print.

> [Warning] **Notice:**
> 
> Do not use a metal tool to inspect the Form 4 resin tank or remove cured resin from the tank. Metal tools may damage the tank film, leading to failed prints or a resin spill.

- Open the printer cover.
- Use the flat edge of the plastic tank scraper to scrape cured resin off of the film.
- Scrape laterally using the flat side of the tool to get its edge under the cured resin.
- Continue scraping or twist the tool to lift the resin off of the film.

### Cleaning the resin tank

Keep the resin tank—especially the top and underside surfaces of the film—clean and free of cured resin and other debris to ensure print quality and extend the lifetime of the printer.
**Cleaning the wear strips**
Form 4 and Form 4L generation resin tanks contain two wear strips, which are mounted above the tank film and protect the film from the mixer. Inspect the wear strips regularly to ensure no debris is caught underneath the tank film.

[IMG] https://formlabs-media.formlabs.com/filer_public/98/3b/983be23e-04c3-463c-af9a-4c95b9511985/f4-resin-tank-remove-wear-strips-2.jpg (alt: alttext)

[IMG] https://formlabs-media.formlabs.com/filer_public/98/3b/983be23e-04c3-463c-af9a-4c95b9511985/f4-resin-tank-remove-wear-strips-2.jpg (alt: alttext)

To clean the resin tank wear strips:

- Wearing gloves, remove the resin tank from the printer and place it on a clean work surface. 
- Remove the mixer from the resin tank and set it aside on a protected surface. Take care not to spill resin when removing the mixer.
- Gently grasp the wear strip and remove it from the resin tank. 
- Apply a small amount of clean IPA to a disposable non-abrasive lint-free wipe and wipe the surface of the wear strip to remove contamination or resin. Allow the wear strip to air dry before reinstalling it.
- Use the plastic tank tool to ensure there is no partially cured resin stuck to the tank film.
- Align the wear strip with the mounting posts along the edge of the resin tank. Align the middle mount points and hook into the mount holes. The two outer mount points click into place. Ensure all mounting points are secured and mount both wear strips.

[IMG] https://formlabs-media.formlabs.com/filer_public/f1/b8/f1b8859b-9c5f-412d-90ae-20e37ea62796/f4-resin-tank-wear-strips-1-annotated.jpg (alt: Form 4 resin tank wear strip mount points)

[IMG] https://formlabs-media.formlabs.com/filer_public/f1/b8/f1b8859b-9c5f-412d-90ae-20e37ea62796/f4-resin-tank-wear-strips-1-annotated.jpg (alt: Form 4 resin tank wear strip mount points)

[IMG] https://formlabs-media.formlabs.com/filer_public/7f/f4/7ff47e20-e087-4b80-8fac-eea11f9efce7/f4l-tank-wear-strips-annotated.jpg (alt: Form 4L resin tank wear strip mount points)

[IMG] https://formlabs-media.formlabs.com/filer_public/7f/f4/7ff47e20-e087-4b80-8fac-eea11f9efce7/f4l-tank-wear-strips-annotated.jpg (alt: Form 4L resin tank wear strip mount points)

- Insert the mixer into the resin tank. Ensure that it moves freely along the wear strips.
**Cleaning the tank film**
The bottom of the Form 4 and Form 4L resin tank is made of a transparent film. Light shines upward through this film to cure the liquid resin in the tank. Any scratches or debris on the tank film will cause defects on printed parts. Resin can cure inside large flaws in the film, creating deposits that can cause errors and print failures. When interacting with the Form 4 or Form 4L resin tank, take care to [avoid scratching, denting, or puncturing the film](/global/support/Resin-tank-damage-and-wear-Form-4-generation/).

> [Warning] **Notice:**
> 
> Do not use paper towels or any other abrasive cleaners to clean the resin tank film. Doing so can scratch the tank film and cause print failures.

To clean the tank film or film underside:

- Empty the liquid resin from the resin tank into an opaque container.
- To clean the tank film: Place the empty resin tank on a clean, flat surface.
 
To clean the film underside: Place the empty resin tank upside-down on a clean, flat surface.
- Apply a small amount of clean IPA to a lint-free cloth.
- Wipe the surface of the film to remove contamination or resin. If visible residue or streaks remain on the tank film following cleaning, use a fresh cloth and additional IPA to wipe down the bottom of the tank until no streaks remain.
**Cleaning the resin tank exterior**

> [Warning] **Notice:**
> 
> Do not allow liquid resin to become caught or to cure between the two layers of the tank film. Resin trapped between the film layers renders the resin tank unusable.

To clean the resin tank exterior:

- Use a lint-free cloth and clean IPA to remove contaminants from the resin tank exterior.
- Keep the sides of the tank clean and free of resin.
- Ensure no debris or resin is present on the bottom of the resin tank, as this will come into contact with the LPU when the tank is returned to a printer.

### Cleaning the plastic tank scraper

Clean the plastic tank scraper after each use to remove excess liquid resin and prevent contamination.
To clean the tank scraper by hand:

- Apply clean IPA to a clean paper towel.
- Carefully wipe the surfaces of the tank scraper to remove resin.
- Allow the tank scraper to air dry.
To clean the tank scraper using the Form Wash:

- Place the tank scraper in the Form Wash basket.
- Set the Form Wash wash cycle for 5 minutes. Increase the wash time for heavily-used solvent.
- Allow the tank scraper to air dry after washing.

### Filtering the resin (optional)

After removing the primary print failure, inspect the resin and tank for other small fragments. While the mixer keeps the print area clear during printing, clean resin and optical transparency in the bottom of the resin tank are always the best way to ensure quality prints.
If you see or feel any resin cured in your tank, it's essential to remove debris by cleaning the tank or the next print will fail. [Use a paint filter](/global/support/Resin-Filtration/) with a "Fine" or 190 micron mesh size to thoroughly strain liquid resin.

### Cleaning the Form 4L resin tank debris catchers

Print failures often leave behind small pieces of cured resin that can easily lead to future print failures or surface defects on your parts. The Form 4L resin tank debris catchers help prevent this by filtering out these pieces of cured resin and sequestering them at the sides of the resin tank, away from the print area.
Clean out the debris catchers if you notice large, loose debris or when they are more than halfway full.

> [Warning] **Note:**
> 
> Early Form 4L resin tanks do not have debris catchers and cannot be retrofitted to use them. If your resin tank does not have debris catchers, be sure to [promptly remove any debris from a previous failed print](https://support.formlabs.com/s/article/Cleaning-after-a-failed-print-Form-4-generation).

To clean the Form 4L resin tank debris catchers:

- Put on a pair of clean nitrile gloves.

- Set the resin tank on a table with the front facing you, in the same orientation you would insert it into the printer. The LevelSense spout should be in the back-left corner.

- Locate the right debris catcher, installed under the lip on the right side of the resin tank. Pinch the removal tabs on the debris catcher. Pull the debris catcher tab up and towards the middle of the resin tank until it comes free. Be careful not to splash the liquid resin in the tank or spill any debris out of the debris catcher.

- Empty the debris catcher and wash out any remaining debris with IPA.

- [Reinstall the debris catcher into the resin tank](https://formlabs--c.vf.force.com/apex/knowledgeLivePreview#f4l-install-debris-catcher).

- Repeat steps 3–5 for the left debris catcher.

[IMG] https://formlabs-media.formlabs.com/filer_public/09/ee/09ee6e13-179a-410e-83de-699d64db2904/f4l-debris-catcher-uninstall.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/09/ee/09ee6e13-179a-410e-83de-699d64db2904/f4l-debris-catcher-uninstall.mp4

### Installing the Form 4L resin tank debris catchers

Reinstall the debris catchers after cleaning out any debris. To install the Form 4L resin tank debris catchers:

- Put on a pair of clean nitrile gloves.
	
- Set the resin tank on a table with the front facing you, in the same orientation you would insert it into the printer. The LevelSense spout should be in the back-left corner.
	
- Locate the right debris catcher, which has the letter **R** printed on its top face. With the letter **R** visible and upright, place the debris catcher into the resin tank.
	
- Slide the right debris catcher towards the right side of the resin tank.
	
- Press the debris catcher into the right side of the resin tank, pushing firmly at both ends. Each end of the debris catch should snap into the tank frame.
	
- Lightly tug on the debris catcher to ensure it is secure. When the debris catcher is properly installed, it does not hang over the inside of the resin tank frame.

[IMG] https://formlabs-media.formlabs.com/filer_public/46/68/4668523e-5268-42c2-8639-dfc679a5816d/f4l-debris-catcher-install.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/46/68/4668523e-5268-42c2-8639-dfc679a5816d/f4l-debris-catcher-install.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/c8/36/c83654c1-dd28-4d08-a733-fabac022c85e/f4l-debris-catcher-correct.jpg (alt: Correctly-installed debris catcher)

[IMG] https://formlabs-media.formlabs.com/filer_public/c8/36/c83654c1-dd28-4d08-a733-fabac022c85e/f4l-debris-catcher-correct.jpg (alt: Correctly-installed debris catcher)

[IMG] https://formlabs-media.formlabs.com/filer_public/38/fe/38feb7dd-fc92-4a79-a53c-056429fb25b5/f4l-debris-catcher-incorrect-annotated.jpg (alt: Incorrectly-installed debris catcher)

[IMG] https://formlabs-media.formlabs.com/filer_public/38/fe/38feb7dd-fc92-4a79-a53c-056429fb25b5/f4l-debris-catcher-incorrect-annotated.jpg (alt: Incorrectly-installed debris catcher)
_Correctly-installed debris catcher_
_Incorrectly-installed debris catcher_

[IMG] https://formlabs-media.formlabs.com/filer_public/18/0d/180dd341-d8af-4fac-8e88-5b46c18cba8b/f4l-debris-catcher-correct-close-annotated.jpg (alt: Correctly-installed debris catcher)

[IMG] https://formlabs-media.formlabs.com/filer_public/18/0d/180dd341-d8af-4fac-8e88-5b46c18cba8b/f4l-debris-catcher-correct-close-annotated.jpg (alt: Correctly-installed debris catcher)

[IMG] https://formlabs-media.formlabs.com/filer_public/04/94/04946e50-771f-4af6-8224-229b8e621069/f4l-debris-catcher-incorrect-close-annotated.jpg (alt: Incorrectly-installed debris catcher)

[IMG] https://formlabs-media.formlabs.com/filer_public/04/94/04946e50-771f-4af6-8224-229b8e621069/f4l-debris-catcher-incorrect-close-annotated.jpg (alt: Incorrectly-installed debris catcher)
_When correctly installed, the tab on the debris catcher sits in the notch in the tank frame. The debris catcher does not hang over the resin tank wall._
_When installed incorrectly, the tab on the debris catcher does not sit in the notch in the tank frame. The debris catcher hangs over the resin tank wall._

- Repeat steps 3–6 for the left catcher, which has the letter **L** printed on its top face.
