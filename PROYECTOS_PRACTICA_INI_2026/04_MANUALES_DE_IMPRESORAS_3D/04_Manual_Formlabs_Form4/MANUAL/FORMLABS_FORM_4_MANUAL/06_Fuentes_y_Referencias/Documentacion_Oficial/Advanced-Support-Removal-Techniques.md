# Advanced support removal techniques

URL: https://formlabs.com/global/support/Advanced-Support-Removal-Techniques/
Descripción SEO: Advanced techniques to reduce post-processing time and improve the surface finish of printed parts.
Tipo: support
Consultado: 2026-12-03


[Supports are often necessary](https://support.formlabs.com//s/article/What-Supports-Do) for successful SLA printing, which makes support removal an essential step in [post-processing printed parts](https://support.formlabs.com//s/article/Form-2-Basic-Finishing-Steps). The Formlabs [Finish Kit](https://support.formlabs.com//s/article/Form-2-Finish-Kit-Setup) includes flush cutters and tweezers to [remove supports](https://support.formlabs.com//s/article/Form-2-Basic-Finishing-Steps#remove-supports).

[IMG] https://formlabs-media.formlabs.com/filer_public/19/c9/19c9f84c-2632-4ea1-a57c-098238e2d1e4/advanced-support-removal-flush-cutters.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/19/c9/19c9f84c-2632-4ea1-a57c-098238e2d1e4/advanced-support-removal-flush-cutters.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/4d/99/4d99a039-6f7e-4d83-a082-0636f466f981/advanced-support-removal-tweezers.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/4d/99/4d99a039-6f7e-4d83-a082-0636f466f981/advanced-support-removal-tweezers.jpg

Use a hobby knife, scalpel, or other sharp tool to separate supports and cut away material from printed parts with delicate features, parts where surface finish is important, or printed parts with geometries that don't allow the use of flush cutters.

> [Warning] **Caution:**
> 
> Finishing tools may have sharp edges. Use with care.

[IMG] https://formlabs-media.formlabs.com/filer_public/60/0e/600eaeed-ec16-4fca-a03e-d86fee931b3f/advanced-support-removal-flush-cutters-fit.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/60/0e/600eaeed-ec16-4fca-a03e-d86fee931b3f/advanced-support-removal-flush-cutters-fit.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/97/24/97249993-bc80-47ec-a836-e976450658b3/advanced-support-removal-internal-supports-tweezers.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/97/24/97249993-bc80-47ec-a836-e976450658b3/advanced-support-removal-internal-supports-tweezers.jpg

### Orienting models and generating supports to minimize post-processing

Consider orienting models to reduce post-processing time and effort. [Editing advanced support settings](https://support.formlabs.com//s/article/Advanced-Support-Structure-Settings) further reduces post-processing.

**Orientation**

[Change a model's orientation](https://support.formlabs.com//s/article/Moving-and-rotating-a-model-in-PreForm) to eliminate suction cups, minima, and other features that cause [print defects](https://support.formlabs.com//s/topic/0TO1Y000000IvzwWAC). Orientation affects the final fit of printed parts, so keep this in mind when preparing models that interlock with other pieces.

[IMG] https://formlabs-media.formlabs.com/filer_public/3a/be/3abec8cb-42a0-49da-a5a1-1482b65bb0cb/advanced-support-removal-gears-orientation.jpg (alt: orientation)

[IMG] https://formlabs-media.formlabs.com/filer_public/3a/be/3abec8cb-42a0-49da-a5a1-1482b65bb0cb/advanced-support-removal-gears-orientation.jpg (alt: orientation)
_Left: A model of a gear oriented so that PreForm generates supports on the gear teeth, which may interfere with fit and functionality. Right: A gear oriented so that there are no supports on the gear teeth._

**Supports**

PreForm generates supports on the side of the model that faces the build platform. For the best surface finish, orient the model so that PreForm places these supports on surfaces that are easier to sand or are not aesthetically important.

[IMG] https://formlabs-media.formlabs.com/filer_public/97/38/9738a074-b71d-44b2-9791-3a7bdbd4c67b/preform-orientation-details-up.jpg (alt: orientation)

[IMG] https://formlabs-media.formlabs.com/filer_public/97/38/9738a074-b71d-44b2-9791-3a7bdbd4c67b/preform-orientation-details-up.jpg (alt: orientation)

[IMG] https://formlabs-media.formlabs.com/filer_public/72/23/722319a0-87aa-473f-9a83-8e83ffc13fa9/preform-orientation-supports-on-details.jpg (alt: orientation)

[IMG] https://formlabs-media.formlabs.com/filer_public/72/23/722319a0-87aa-473f-9a83-8e83ffc13fa9/preform-orientation-supports-on-details.jpg (alt: orientation)
_Left: A model of a gear oriented so that PreForm generates supports on the gear teeth, which may interfere with fit and functionality. Right: A gear oriented so that there are no supports on the gear teeth._
_Right: The same model with small details facing away from the build platform so that PreForm generates supports on less detailed surfaces._

Resize or change the location of touchpoints to make supports easier to remove, as long as the model remains properly supported. PreForm shades undersupported areas in red and shows a warning if the model needs more support.

### Removing supports

Certain techniques make it easier to remove supports and preserve the surface finish of printed parts. Position flush cutters close to the surface of the part so that cutting the support is less likely to leave a divot or nub on the surface.

[IMG] https://formlabs-media.formlabs.com/filer_public/8c/20/8c20af6a-3aeb-4eee-8602-cb75b9dc7c6b/advanced-support-removal-flush-cutters.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/8c/20/8c20af6a-3aeb-4eee-8602-cb75b9dc7c6b/advanced-support-removal-flush-cutters.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/95/ee/95eefb7d-88b1-46da-b858-58aca0f0aee8/support-marks.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/95/ee/95eefb7d-88b1-46da-b858-58aca0f0aee8/support-marks.jpg
_Left: Cut supports close to the surface._
_Right: Support marks on a printed part._

Further post-processing may be necessary to remove support marks on part surfaces.

> [Warning] **Caution:**
> 
> Wear safety glasses to protect eyes from displaced support fragments.

**Work from outside edges toward the center**
Snip and break off individual supports at the raft’s perimeter to allow access to supports at the center of the print. Take care to cut supports in such a way that they do not leave cracks or divots. Align flush cutters close to printed part surfaces to save time when sanding.

[IMG] https://formlabs-media.formlabs.com/filer_public/f7/68/f768ddaf-cc83-4413-95cc-9f02f37a3654/advanced-support-removal-work-inward.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/f7/68/f768ddaf-cc83-4413-95cc-9f02f37a3654/advanced-support-removal-work-inward.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/47/5c/475c8e55-1651-4402-ae12-103e6c774565/advanced-support-removal-work-inward-2.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/47/5c/475c8e55-1651-4402-ae12-103e6c774565/advanced-support-removal-work-inward-2.jpg

**Break apart the raft**
Break the raft into sections, but only if doing so does not break the printed part. This step is especially useful if there are multiple models in one print job.

[IMG] https://formlabs-media.formlabs.com/filer_public/b5/cd/b5cd914a-4c30-4ffe-8cc6-6bf677a6a615/advanced-support-removal-separate-models.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/b5/cd/b5cd914a-4c30-4ffe-8cc6-6bf677a6a615/advanced-support-removal-separate-models.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/79/0d/790d7c9a-dac4-4f4d-95ce-6b71def15edd/advanced-support-removal-break-raft.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/79/0d/790d7c9a-dac4-4f4d-95ce-6b71def15edd/advanced-support-removal-break-raft.jpg

**Fine details**
Sometimes placing supports on delicate features is unavoidable. Be careful when post-processing delicate prints to avoid breaking off small features. Remove these supports with a very sharp hobby knife, tweezers, or a small file.

[IMG] https://formlabs-media.formlabs.com/filer_public/98/02/98021beb-f2b7-4dd5-9faf-491c429a8b97/advanced-support-removal-breakage.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/98/02/98021beb-f2b7-4dd5-9faf-491c429a8b97/advanced-support-removal-breakage.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/c5/57/c55776de-745f-4e06-bf9b-185f649de303/advanced-support-removal-hobby-knife.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/c5/57/c55776de-745f-4e06-bf9b-185f649de303/advanced-support-removal-hobby-knife.jpg
_Left: Take care when removing supports from small features to avoid damage._
_Right: Consider removing supports from small features with a hobby knife._

**Breaking away multiple supports**
Peel away large sections of supports only if surface finish and integrity of features are not a consideration.

[IMG] https://formlabs-media.formlabs.com/filer_public/84/15/84159970-671a-4f3e-9178-f8a4c3939ac2/advanced-support-removal-peeling-supports.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/84/15/84159970-671a-4f3e-9178-f8a4c3939ac2/advanced-support-removal-peeling-supports.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/e8/06/e80635e6-0aad-46ab-962a-ea50bcb19fcb/advanced-support-removal-peeling-supports-2.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/e8/06/e80635e6-0aad-46ab-962a-ea50bcb19fcb/advanced-support-removal-peeling-supports-2.jpg
