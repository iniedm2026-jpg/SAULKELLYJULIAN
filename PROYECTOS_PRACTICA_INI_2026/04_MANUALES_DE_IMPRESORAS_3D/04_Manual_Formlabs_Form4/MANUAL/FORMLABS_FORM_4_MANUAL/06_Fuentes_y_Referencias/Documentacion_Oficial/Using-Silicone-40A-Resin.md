# Using Silicone 40A Resin

URL: https://formlabs.com/global/support/Using-Silicone-40A-Resin/
Descripción SEO: Silicone 40A Resin is a pure silicone which combines the material properties of cast silicone with the benefits of 3D printing.
Tipo: support
Consultado: 2026-12-03


> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

Silicone 40A Resin is a pure silicone, without added monomer or acrylate, which combines the material properties of cast silicone with the benefits of 3D printing. Use Silicone 40A Resin to fabricate soft, pliable, and durable parts.
Printing with Silicone 40A Resin eliminates the need for tooling and labor-intensive casting processes, enabling you to produce custom silicone parts with isotropic properties and complex geometries that aren’t possible with casting or molding.
To learn more about the performance or specific material properties of Silicone 40A Resin, refer to the [Safety Data Sheet (SDS) and Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

> [Warning] **Recommended for:**
> 
> 	
> - Seal, gaskets, actuators and connectors
> 	
> - Wearables and flexible consumer products
> 	
> - Flexible fixtures and masking masters
> 	
> - Keypads, buttons, and human-machine interaction devices

> [Warning] **Not recommended for:**
> 
> 	
> - Unsupported thin-walled geometries (thinner than 0.7 mm)
> 	
> - Long-term UV exposure

### Required resources

**Made by Formlabs:**

- Compatible Formlabs SLA printer with [up-to-date firmware](/global/support/Firmware-Release-Notes/#latest)
- PreForm software ([most recent version](https://formlabs.com/global/software/#preform))
- Build platform
- Resin tank
- Silicone 40A Resin
- Form Wash or Finish Kit
- Form Cure or Form Cure L

> [Warning] **Notice:**
> 
> Use a dedicated build platform and resin tank when printing with Silicone 40A Resin. Using the same consumables across multiple resin types can lead to print failures when printing with Silicone 40A Resin.

**Made by third parties:**

| Item | Supplier | Notes |
| --- | --- | --- |
| Vevor UltraSonic Cleaner or a similar ultrasonic cleaner in the 35–45 kHz frequency range | [Amazon](https://www.amazon.com/VEVOR-Ultrasonic-Professional-Stainless-Cleaning/dp/B0D548MBZR) | For washing Silicone 40A parts with IPA |
| IPA (99% or higher) | [Amazon (USA)](https://www.amazon.com/Amazon-Brand-Isopropyl-Antiseptic-Technical/dp/B07J62C1K5) /   /  [3d-basics.com (EU) ](https://3d-basics.com/Solvents/) | To make wash solvent blend for washing Silicone 40A parts |
| N-Butyl Acetate | [Amazon (USA)](https://www.amazon.com/butyl-acetate/s?k=butyl+acetate) /   /  [3d-basics.com (EU) ](https://3d-basics.com/us/n-Butyl-Acetate-5L) | To make wash solvent blend for washing Silicone 40A parts |
| Glass beaker (at least 500 mL in size) | [Amazon](https://www.amazon.com/Karter-Scientific-213A2-Borosilicate-Beaker/dp/B006UKICJA/ref=sr_1_3?crid=3VJOCBFACMSIU&keywords=glass+beaker&qid=1674134423&sprefix=glass+beaker%2Caps%2C100&sr=8-3) | To submerge Silicone 40A parts in water during the post-cure step |
| Febreze HD (optional) | [Amazon](https://www.amazon.com/Febreze-Freshener-Heavy-Crisp-Clean/dp/B01M4RLBJU/ref=sr_1_1?crid=1AB5C8QCC8H8P&keywords=febreze+hd&qid=1694393826&s=industrial&sprefix=febreze+hd%2Cindustrial%2C102&sr=1-1-catcorr) | For masking of odor of printed Silicone 40A parts |
| 1.5 Gallon Glass Jar (optional) | [Amazon](https://www.amazon.com/Anchor-Hocking-Montana-Sealed-Gallon/dp/B000M9SPJW/ref=sxts_b2b_sx_reorder_acb_customer?content-id=amzn1.sym.44ecadb3-1930-4ae5-8e7f-c0670e7d86ce%3Aamzn1.sym.44ecadb3-1930-4ae5-8e7f-c0670e7d86ce&crid=3EZU52NGMFUD5&cv_ct_cx=1.5+gallon+jar&keywords=1.5+gallon+jar&pd_rd_i=B000M9SPJW&pd_rd_r=517f45ca-ec4a-41e3-87d1-9b8e4a000647&pd_rd_w=8npiY&pd_rd_wg=2dluO&pf_rd_p=44ecadb3-1930-4ae5-8e7f-c0670e7d86ce&pf_rd_r=PHZQ5DZV33VEZ8ENF6JQ&qid=1694393855&s=industrial&sbo=RZvfv%2F%2FHxDF%2BO5021pAnSA%3D%3D&sprefix=1.5+gallon+jar%2Cindustrial%2C104&sr=1-1-62d64017-76a9-4f2a-8002-d7ec97456eea) | For storing wash solvent and washing printed Silicone 40A parts if not using a Form Wash |
| Ultrasonic cutting knife (optional) | [Amazon](https://www.amazon.com/Honda-Cutters-ZO-41-ultrasonic-cutter/dp/B00KCAKZ7G) | For removing support nubs on Silicone 40A parts |

### Printing with Silicone 40A Resin for the first time

To familiarize yourself with the Silicone 40A Resin workflow, Formlabs recommends printing simpler parts like this watch strap or lattice ([FORM file](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/lattice_watch_straps_silicone_40A.form), [STL file](https://s3.amazonaws.com/servicecloudassets.formlabs.com/media/Materials/Silicone%2040A%20Resin/lattice_watch_Silicone40A_STLs.zip)) that you can print directly on the build platform without supports.

As you start to print your own models, be sure to follow our [design guidelines for Silicone 40A Resin](/global/support/Design-guidelines-and-tearaway-supports-for-Silicone-40A-Resin/) and to properly orient and support your parts.

In particular:

- For best results, print parts directly on the build platform with no or minimal supports, or with custom designed tearaway supports. If your parts require additional supports, use auto-orient and default supports in PreForm.

- Ensure that the build platform is clean and [properly aligned](/global/support/Adjusting-build-platform-parallelism-Form-4-generation/) for improved adherence.

- Models with no radius or a small radius around the base print more reliability than those with a larger radius.

- Print parts with overhangs and large cross-sectional areas close to the build platform when possible.

[IMG] https://formlabs-media.formlabs.com/filer_public/41/06/41068fe9-d9ec-4e30-949a-b6400f61c4f9/silicone-40a-watch-strap.jpg (alt: Silicone 40A Resin watch strap)

[IMG] https://formlabs-media.formlabs.com/filer_public/41/06/41068fe9-d9ec-4e30-949a-b6400f61c4f9/silicone-40a-watch-strap.jpg (alt: Silicone 40A Resin watch strap)

### Supporting Silicone 40A Resin

> [Warning] **Notice:**
> 
> For guidance about designing parts, read the support article [Design guidelines and tearaway supports for Silicone 40A Resin](/global/support/Design-guidelines-and-tearaway-supports-for-Silicone-40A-Resin/).

When orienting parts in PreForm and generating supports:

- [Orient parts](/global/support/Model-Orientation/) according to Formlabs best practices.
- Print directly on the build platform when possible.
- Formlabs recommends having a dedicated build platform for printing with Silicone 40A Resin, since cross-contamination with other resins can cause print failures.
- Orient parts so that the bulk of the part or feature is closer to the build platform.
- [Angle important surfaces away from the build platform](/global/support/Moving-and-rotating-a-model-in-PreForm/#selecting-a-base).
- Orient long parts parallel to the build platform. The maximum aspect ratio recommended for printing perpendicularly to the build platform is 8:1.
- [Orient to avoid cups](/global/support/Preventing-suction-cups-in-PreForm/), which PreForm highlights in yellow.
- If surface finish is a concern, you may wish to reduce the size of support touchpoints, although this may increase the risk of print failures.
To prepare a model for printing in PreForm:

- [Open a model](/global/support/Opening-a-model-in-PreForm/).
- [Select the resin, resin version, and the desired layer thickness](https://support.formlabs.com/s/article/Changing-material-and-layer-thickness-in-PreForm).
- [Orient to preserve fine details](/global/support/Model-Orientation/).
- [Generate supports](https://support.formlabs.com/s/article/What-Supports-Do).
- [Send the print job to the printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/).

### Washing

Follow the instructions in the [Silicone 40A Resin IPA sonication wash guide](/global/support/Silicone-40A-IPA-Sonication-wash-guide/) for best results with washing Silicone 40A parts.
Alternatively, Silicone 40A parts can be washed in a mixture of 80% IPA and 20% n-Butyl Acetate. For example, if using the Form Wash V1, add a 2 L bottle of n-Butyl Acetate to the wash bucket and then fill to the maximum fill line with IPA. The Form Wash V2 has multiple fill lines on the wash bucket, corresponding to 7, 10, and 14 L, so use 1.4, 2, or 2.8 L of n-Butyl Acetate, respectively. Formlabs has not tested the efficacy of this solvent mixture with other materials and does not recommend using it to wash parts printed in other Formlabs resins. Do not wash with IPA alone unless following the [Silicone 40A Resin IPA sonication wash guide](/global/support/Silicone-40A-IPA-Sonication-wash-guide/).

> [Warning] **Notice:**
> 
> - Only use Formlabs-approved solvents with the Form Wash.
> - Only use n-Butyl Acetate/IPA mixture in an unused Form Wash bucket that has not been exposed to other solvents.
> - Once a Form Wash bucket has been used with n-Butyl Acetate, do not switch to pure IPA. Doing so risks compromising the integrity of the bucket plastic.
> - If you notice cracking or crazing on your Form Wash bucket, discontinue use immediately, empty of solvent, and contact Formlabs.

The Form Wash agitates the solvent bath and removes parts from the bath after a set time. Wash parts according to the support article [Form Wash time settings](/global/support/Form-Wash-Time-Settings/). Pay particular attention to information that affects mechanical properties or biocompatibility requirements.
If the model is hollow or has internal channels, ensure liquid resin is flushed out thoroughly from these features. Allow parts to fully dry before post-curing.

### Removing supports

For the best results, Formlabs recommends removing supports after washing but before post-curing. For the best surface finish, pull gently at support structures and slide a sharp hobby knife along the part surface. Take care not to damage the part itself. You may wish to use an ultrasonic cutter for greater precision.
It may be possible to simply pull off supports connected to thicker parts, but remove supports on fine features or thin walls using flush cutters or a hobby knife.
You may also wish to use miniature mounted Scotch Brite wheels and a rotary tool to grind down support marks on green or post-cured parts.

### Post-curing requirements

Silicone 40A Resin requires post-curing to reach its optimal mechanical properties. Post-cure Silicone 40A Resin in water in a glass beaker placed inside the Form Cure.
Post-cured silicone parts have a harmless odor that dissipates with time. To mask this odor, add Febreze HD to the water in the glass beaker before post-curing. For each 500 mL of water, add 12.5 g of Febreze HD. To measure the amount of Febreze needed, spray around 12.5 grams of Febreze HD into an empty container on a tared scale.
Refer to the support article [Form Cure time and temperature settings](/global/support/Form-Cure-Time-and-Temperature-Settings/) for post-curing recommendations.

### Adhesives

Before using adhesives, ensure that parts have been thoroughly washed and dried and that no surfaces are tacky or dusty. To ensure successful bonding, Formlabs recommends using a primer such as the DOWSIL 1200 series or a medical primer before using adhesives. Follow the manufacturer's instructions for using these primers to ensure best results.
After the primer has dried, use a silicone adhesive such as DOWSIL 734. Do not use cyanoacrylate glues, as they are brittle and leave a crust on the silicone.

### Additional resources

- [Design guidelines and tearaway supports for Silicone 40A](/global/support/Design-guidelines-and-tearaway-supports-for-Silicone-40A-Resin/)
- [Advanced tips for printing with Silicone 40A Resin](/global/support/Advanced-tips-for-printing-with-Silicone-40A-Resin/)
- [Troubleshooting issues with parts printed in Silicone 40A Resin](/global/support/Troubleshooting-issues-with-parts-printed-in-Silicone-40A-Resin/)
- [Silicone 40A Resin safety data sheet (SDS)](https://formlabs.com/global/materials/#data-sheets)
- [Biocompatibility certification (ISO-10993) for Silicone 40A Resin](https://media.formlabs.com/m/43f50acb9d682a1b/original/-ENUS-Silcone-40A-Biocompatibility-Certification.pdf)
