# Using IBT Resin

URL: https://formlabs.com/global/support/Using-IBT-Resin/
Descripción SEO: IBT Resin is a resin designed for manufacturing biocompatible indirect bonding trays for orthodontic bracket placement. The appliance allows orthodontists to place and bond all brackets at the same time.
Tipo: support
Consultado: 2026-12-03


> [Warning] **Notice:**
> 
> To avoid damage to equipment, check the resin tank compatibility table in [Choosing the right material](/global/support/Choosing-the-Right-Material/) to confirm you are using a resin tank that is compatible with this material.

IBT Resin is a resin designed for manufacturing indirect bonding trays for orthodontic bracket placement. The transparent, flexible material holds brackets in place for installation and bonding. The appliance allows orthodontists to place and bond all brackets at the same time, reducing chair time and increasing patient comfort.
Digital case planning eliminates the need for physical models and streamlines the process. The material is designed so that if excess force is applied during removal, the appliance will tear instead of altering bracket placement.
IBT Resin prints at 100 microns.

[IMG] https://formlabs-media.formlabs.com/filer_public/8a/84/8a84a8df-2006-433a-8059-e76289f3c189/ibt-resin-brackets.png (alt: Indirect bonding tray with orthodontic brackets)

[IMG] https://formlabs-media.formlabs.com/filer_public/8a/84/8a84a8df-2006-433a-8059-e76289f3c189/ibt-resin-brackets.png (alt: Indirect bonding tray with orthodontic brackets)

> [Warning] **Note:**
> 
> To learn more about the performance or specific material properties of IBT Resin, please refer to the [ Safety Data Sheet (SDS)](https://formlabs.com/global/materials/#data-sheets) and [Technical Data Sheet (TDS)](https://formlabs.com/global/materials/#data-sheets). Always consult the SDS as the primary source of information to understand safety and handling of Formlabs materials.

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
> - IBT Resin
> 
> - [Form Wash](https://support.formlabs.com/s/article/Form-Wash-System-Overview) or [Finish Kit](/global/support/Form-2-Finish-Kit-Setup/)
> 
> - [Form Cure](/global/support/Form-Cure-Overview-and-Set-Up/)

> [Warning] **Made by third parties:**
> 
> 	
> - Desktop scanner
> 	
> - Cutting and finishing tools
> 	
> - Dental design software or outsourcing to a dental design provider
> 	
> - Opaque or amber containers for appliance storage
> 	
> - CBCT scanner (optional)
> 	
> - Isopropyl alcohol (IPA) ≥96%

### Workflow overview

> [Warning] **Notice:**
> 
> This is an abbreviated version of [Indirect Bonding Trays for Orthodontic Bracket Placement With Formlabs 3D Printers](https://media.formlabs.com/m/50a3bfa150551d2b/original/-ENUS-IBT-Application-Guide.pdf) [en]. Read the application guide for detailed instructions about the workflow for IBT Resin.

### Scan

In order to 3D print an indirect bonding tray, use a scanner to collect anatomical data of the patient’s dentition. Some CAD software also uses CBCT data when available.

### Design

Use orthodontic CAD software to plan the treatment and design the indirect bonding tray before printing. Choose software that offers open STL file export. The exact design steps vary for each software package, so contact the software provider for more details.

### Print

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
Always position the appliance with the intaglio surface facing away from the build platform. Bar-type appliances can be oriented flat on the build platform.

[IMG] https://formlabs-media.formlabs.com/filer_public/d7/b4/d7b40733-b5b5-41ce-b0ec-366b8ad3250e/ibt-resin-bar-appliance-preform.png (alt: Bar type appliance oriented flat on the build platform)

[IMG] https://formlabs-media.formlabs.com/filer_public/d7/b4/d7b40733-b5b5-41ce-b0ec-366b8ad3250e/ibt-resin-bar-appliance-preform.png (alt: Bar type appliance oriented flat on the build platform)

Orient offset type appliances parallel to the build platform or at a maximum of 45°. Once in position, automatically generate supports in PreForm.

> [Warning] **Note:**
> 
> Uncheck the **Internal Supports** box to prevent generation of unnecessary support structures.

[IMG] https://formlabs-media.formlabs.com/filer_public/7a/fb/7afb6bd2-4497-42f2-8d09-1ba098d6fe5c/ibt-resin-offset-appliance-preform.png (alt: Offset type appliance oriented in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/7a/fb/7afb6bd2-4497-42f2-8d09-1ba098d6fe5c/ibt-resin-offset-appliance-preform.png (alt: Offset type appliance oriented in PreForm)

> [Warning] **Notice:**
> 
> For full compliance and biocompatibility, IBT Resin requires a dedicated resin tank, build platform, and Finish Kit, which should not be used with any other resins.

### Washing

Follow the part washing recommendations in the [manufacturing guide](https://media.formlabs.com/m/52c8689edbfac144/original/IBT-Manufacturing-Guide.pdf) for the clearest and best possible results. Improper washing can lead to suboptimal mechanical and biocompatibility properties.

### Post-curing requirements

Follow the post-curing recommendations in the [manufacturing guide](https://media.formlabs.com/m/52c8689edbfac144/original/IBT-Manufacturing-Guide.pdf) for the clearest and best possible results. Improper post-curing can lead to suboptimal mechanical and biocompatibility properties.

If the appliance has supports, remove them using the flush cutters provided in the [Finish Kit](/global/support/Form-2-Finish-Kit-Setup/) or sharp scissors.

[IMG] https://formlabs-media.formlabs.com/filer_public/d5/0a/d50adf1a-cac6-404d-a8f1-fcdb025784e7/ibt-resin-removing-supports.jpg (alt: Removing supports from indirect bonding tray)

[IMG] https://formlabs-media.formlabs.com/filer_public/d5/0a/d50adf1a-cac6-404d-a8f1-fcdb025784e7/ibt-resin-removing-supports.jpg (alt: Removing supports from indirect bonding tray)

### Additional resources

- Indirect Bonding Trays for Orthodontic Bracket Placement With Formlabs 3D Printers [[en](https://media.formlabs.com/m/50a3bfa150551d2b/original/-ENUS-IBT-Application-Guide.pdf)] [[de](https://media.formlabs.com/m/3492247393e1da91/original/-DE-Application-Guide-3D-Printing-Splints-with-Formlabs-SLA-Printers.pdf)] [[es](https://media.formlabs.com/m/41c000cd71a447ae/original/-ES-Application-Guide-3D-Printing-Splints-with-Formlabs-SLA-Printers.pdf)] [[fr](https://media.formlabs.com/m/21e02980d6540b6d/original/-FR-Application-Guide-3D-Printing-Splints-with-Formlabs-SLA-Printers.pdf)] [[it](https://media.formlabs.com/m/524acc7b9dca22e9/original/-IT-Application-Guide-3D-Printing-Splints-with-Formlabs-SLA-Printers.pdf)]

- [IBT Resin instructions for use](https://media.formlabs.com/m/5f6d098ae2d7ddfa/original/IBT-Resin-Instructions-for-Use.pdf)

- [IBT Resin manufacturing guide](http://media.formlabs.com/m/52c8689edbfac144/original/IBT-Manufacturing-Guide.pdf)

- [IBT Resin safety data sheet (SDS)](https://formlabs.com/global/3d-printers/form-3/tech-specs/#data-sheets)
