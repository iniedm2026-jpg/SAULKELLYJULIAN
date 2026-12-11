# Using Surgical Guide Resin

URL: https://formlabs.com/global/support/Using-Surgical-Guide-Resin/
Descripción SEO: Surgical Guide Resin is designed for 3D printing surgical guides, drilling templates, pilot drill guides, and device sizing templates. Learn to print, sterilize, and cure Surgical Guide Resin to prepare for dental surgeries.
Tipo: support
Consultado: 2026-12-03


> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

Surgical Guide Resin is a material designed for 3D printing Class I devices such as surgical guides, drilling templates, pilot drill guides, and device sizing templates. Developed specifically for Formlabs printers and rigorously tested with autoclaves, solvents, and implant systems, this material was designed to work with Formlabs SLA printers for improved part quality, accuracy, and mechanical properties.

[IMG] https://formlabs-media.formlabs.com/filer_public/ae/55/ae55e5bc-fc5b-4d5c-9d5c-186587e8f7dc/surgical-guide-resin.jpg

[IMG] https://formlabs-media.formlabs.com/filer_public/ae/55/ae55e5bc-fc5b-4d5c-9d5c-186587e8f7dc/surgical-guide-resin.jpg

**Recommended for:**

- Surgical guides
- Drilling templates
- Pilot drill guides
- Device sizing templates

> [Warning] **Note:**
> 
> To learn more about the performance or specific material properties of Surgical Guide Resin, please refer to the [ Safety Data Sheet (SDS)](https://formlabs.com/global/materials/#data-sheets) and [Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

### Comparison with other materials

Surgical Guide Resin is designed with relatively high elongation and ultimate tensile strength to minimize brittleness and breakage seen in similar materials. When compared to Dental SG Resin, the higher flexural strength and flexural modulus of Surgical Guide Resin exceed ISO standard requirements to deliver a stronger performance with the consistency needed for dental guided surgeries. See the table below for a comparison of relevant material properties that meet minimum ISO standards:

| Mechanical Property | Dental SG Resin | Surgical Guide Resin |
| --- | --- | --- |
| Flexural Strength | ≥ 50 MPa | ≥70 MPa |
| Flexural Modulus | ≥1500 MPa | ≥2000 MPa |

To learn more about the performance properties of Formlabs resins, refer to the [library of material properties datasheets](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets).

### Required resources

> [Warning] **Made by Formlabs:**
> 
> - [Biocompatible Formlabs SLA printer](/global/support/Checking-a-printer-s-model-type/) with [up-to-date firmware](/global/support/Firmware-Release-Notes/)
> 
> - PreForm software ([most recent version](https://formlabs.com/global/software/#preform))
> 
> - [Compatible resin tank](/global/support/Choosing-the-Right-Material/)
> 
> - Build platform
> 
> - Surgical Guide Resin
> 
> - [Form Wash](https://support.formlabs.com/s/article/Form-Wash-System-Overview) or [Finish Kit](/global/support/Form-2-Finish-Kit-Setup/)
> 
> - [Form Cure](/global/support/Form-Cure-Overview-and-Set-Up/)

> [Warning] **Made by third parties:**
> 
> 	
> - Surgical guide treatment planning and design software (CAD)
> 	
> - Intraoral or desktop optical scanner
> 	
> - CBCT scanner
> 	
> - Metal guide sleeve

### Workflow overview

> [Warning] **Notice:**
> 
> This is an abbreviated version of the application guide [3D Printing Surgical Guides](https://dental.formlabs.com/global/indications/surgical-guides/guide/) [en]. Read the application guide for detailed instructions about the workflow for Surgical Guide Resin.

### Scan

Collect anatomical data of the patient’s dentition using an optical scanner. Scan the patient's dentition directly with an intraoral scanner or use a desktop optical scanner to scan a polyvinyl siloxane (PVS) impression or model. To make a fully limited surgical guide, also capture the anatomy of the patient’s osteotomy with a cone-beam computed tomography (CBCT) scanner.
Align the intraoral scan and the CBCT scan using both manual point-of-interest identification tools and automatic tools for detailed alignment. Identify the mandibular nerve, if applicable.

### Design

Use a dental CAD software package to design the surgical guide. For the best retention and accuracy, use full arch guides. The exact design steps vary for each software package, so contact the software provider for details on generating a splint from patient scans. Choose software that offers open STL file export.
Adjust design settings carefully for each guide to ensure safety, precision, and comfort. Design surgical guides on the Form 2 by following the guidelines below to ensure strong, durable results. Modify the recommended design setting values based on the brand and size of the guide sleeves being used.

| Design Setting | Recommended Minimum Default Value | Recommended Maximum Default Value |
| --- | --- | --- |
| **Wall Thickness** /  Ensures structural stability, should be large enough for sufficient strength and durability. | 2.0 mm | n/a |
| **Offset From Teeth** /  Impacts how tightly the guide fits on the patient’s teeth—higher values will fit more loosely, lower values will fit more tightly. | 0.050 mm | 0.070 mm |
| **Offset From Sleeve** /  Ensures a tight press fit when inserting the metal guide sleeve. | 0.000 mm | 0.040 mm |

### Printing with Surgical Guide Resin

> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

[Install](/global/support/Install-PreForm-Software/) or [update](/global/support/How-do-I-update-PreForm/) PreForm, then set up the next print job.
To prepare a model for printing in PreForm:

- [Open a model](/global/support/Opening-a-model-in-PreForm/).
- [Select the resin, resin version, and the desired layer thickness](https://support.formlabs.com/s/article/Changing-material-and-layer-thickness-in-PreForm).
- [Orient to preserve fine details](/global/support/Model-Orientation/).
- [Generate supports](https://support.formlabs.com/s/article/What-Supports-Do).
- [Send the print job to the printer](/global/support/Sending-a-print-job-from-PreForm-to-a-printer/).

[IMG] https://formlabs-media.formlabs.com/filer_public/c2/d5/c2d5fc75-9828-4239-9a12-c98f6e283228/surgical-guide-resin-orientation.png

[IMG] https://formlabs-media.formlabs.com/filer_public/c2/d5/c2d5fc75-9828-4239-9a12-c98f6e283228/surgical-guide-resin-orientation.png

- Orient parts horizontally with the intaglio surface facing away from the build platform.
- If printing more than one surgical guide in a single print, manipulate the placement of each model on the build platform for the best fit.

[IMG] https://formlabs-media.formlabs.com/filer_public/e2/25/e225cda6-11be-4c2e-a903-54aa1b40293b/surgical-guide-resin-supports.png

[IMG] https://formlabs-media.formlabs.com/filer_public/e2/25/e225cda6-11be-4c2e-a903-54aa1b40293b/surgical-guide-resin-supports.png

- Generate supports using the auto-generation feature in PreForm.

[IMG] https://formlabs-media.formlabs.com/filer_public/19/82/19826265-3df2-4e08-9a67-3f193a32a128/surgical-guide-resin-touchpoints.png

[IMG] https://formlabs-media.formlabs.com/filer_public/19/82/19826265-3df2-4e08-9a67-3f193a32a128/surgical-guide-resin-touchpoints.png

- Avoid placing supports near the guide sleeve holes or on intaglio surfaces.
- Use the manual support editing feature to add or remove supports as needed.
Thoroughly agitate the resin cartridge by shaking and rotating it several times. Insert the resin tank, resin cartridge, and build platform into the printer.

> [Warning] **Notice:**
> 
> For full compliance and biocompatibility, Surgical Guide Resin requires a dedicated resin tank, build platform, and finishing kit, which should only be used with other Formlabs resins for biocompatible applications.

### Washing

Follow the part washing recommendations in the [manufacturing guide](https://media.formlabs.com/m/5e0c32e6028bfe9b/original/Surgical-Guide-Manufacturing-Guide.pdf) for the clearest and best possible results. Improper washing can lead to suboptimal mechanical and biocompatibility properties.

### Post-curing requirements

Follow the post-curing recommendations in the [manufacturing guide](https://media.formlabs.com/m/5e0c32e6028bfe9b/original/Surgical-Guide-Manufacturing-Guide.pdf) for the clearest and best possible results. Improper post-curing can lead to suboptimal mechanical and biocompatibility properties.

### Removing supports

> [Warning] **Notice:**
> 
> Remove supports only after post-curing to prevent parts from warping.

Use the flush cutters included in the Formlabs Finish Kit or other part removal tools to carefully cut the supports at touch points attached to the surgical guide. Use caution when removing supports, as the post-cured material may be brittle. Supports can also be removed using other specialized appliances, such as cutting disks or round cutting instruments like carbide burs.
For instructions on post-processing, disinfection, sterilization and assembly, consult the application guide [3D Printing Surgical Guides](https://dental.formlabs.com/global/indications/surgical-guides/guide/) [en].

### Biocompatibility

Surgical Guide Resin is non cytotoxic, not a sensitizer, non irritating and complies with ISO 10993-1:2018.

### Additional resources

- [Surgical Guide Resin EC Declaration of Conformity](https://dental-media.formlabs.com/filer_public/ca/1b/ca1bbd27-d09b-4bec-b851-2be3479c5ff2/sgv2-declaration_of_conformity.pdf)

- [Formlabs Biocompatible Product Availability](https://media.formlabs.com/m/2ef5d0e793d75111/original/-EN-Formlabs-Biocompatible-Product-Availability.pdf)

- Surgical Guide Resin Instructions for Use [[en](https://dental-media.formlabs.com/filer_public/56/69/566945b9-11c8-417a-a3e2-e88ec38668f5/surgicalguideifu.pdf)]

- [Surgical Guide Resin manufacturing guide](https://media.formlabs.com/m/5e0c32e6028bfe9b/original/Surgical-Guide-Manufacturing-Guide.pdf)

- 3D Printing Surgical Guides [[en](https://dental.formlabs.com/global/indications/surgical-guides/guide/)] [[fr](https://media.formlabs.com/m/60cf6f5f006e6011/original/3D-Printing-Surgical-Guides-with-the-Form-2-FR-.pdf)]

- 3D Printing Surgical Guides [[en]](https://dental.formlabs.com/global/indications/surgical-guides/guide/) [[de](http://dental.formlabs.com/de/indications/surgical-guides/guide/)] [[fr](http://dental.formlabs.com/fr/indications/surgical-guides/guide/)] [[it](https://dental.formlabs.com/global/it/indications/surgical-guides/guide/)] (web version)

- Surgical Guide Resin Technical Data Sheet [[en](https://media.formlabs.com/m/f2b3dfba18182bd/original/-ENUS-Surgical-Guide-Technical-Data-Sheet.pdf)] [[es](https://media.formlabs.com/m/31a233d74ae4eec8/original/-ES-Surgical-Guide-Technical-Data-Sheet.pdf)] [[fr](https://media.formlabs.com/m/52495f75b3970131/original/-FR-Surgical-Guide-Technical-Data-Sheet.pdf)] [[it](https://media.formlabs.com/m/573581b5fcf56d16/original/-IT-Surgical-Guide-Technical-Data-Sheet.pdf)] [[zh](https://media.formlabs.com/m/5a6280a4ec8e0cf3/original/-ZH-Surgical-Guide-Technical-Data-Sheet.pdf)]

- [Surgical Guide Resin Safety Data Sheet (SDS)](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets)

- [Surgical Guide Resin sterilization report](https://media.formlabs.com/m/9193ac60344d47d/original/-ENUS-Sterilization-Results-Surgical-Guide.pdf)
