# Opening a model in PreForm

URL: https://formlabs.com/global/support/Opening-a-model-in-PreForm/
Descripción SEO: Open a model in PreForm to prepare the file for printing.
Tipo: support
Consultado: 2026-12-03


PreForm supports a [wide variety of 3D model file formats](#file-formats). To open a single file or multiple files to print on the same build platform:

- [Open PreForm](https://support.formlabs.com//s/article/Opening-PreForm).
- In the menu bar, click **File > Open**. The **Open File** window appears.
- Select at least one file. To select multiple models:
 
- Press and hold the Command key on macOS or the CTRL key on Windows.

- Click **Open**. The selected models appear in PreForm.

[IMG] https://formlabs-media.formlabs.com/filer_public/c7/a8/c7a83b8a-0254-4433-a165-eb5ba3bf7567/open-model-preform-3-0.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/c7/a8/c7a83b8a-0254-4433-a165-eb5ba3bf7567/open-model-preform-3-0.mp4

Starting with PreForm 3.62.0, PreForm supports projects—you can set up builds across different printers and materials, switch between them from the new project panel, and move parts freely as your project plan evolves. On PreForm 3.62.0 or later, opening a FORM file gives you the option to to open it as a new project (overwriting the current project and any builds it contains) or add the build or builds in the FORM file to your current project. Note that while you can open multiple model files at once, you can only import one FORM file at a time this way.

[IMG] https://formlabs-media.formlabs.com/filer_public/30/5c/305c6417-5db2-4b6e-93fc-3d19ee317af3/form-file-overwrite-project.png (alt: Opening a project in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/30/5c/305c6417-5db2-4b6e-93fc-3d19ee317af3/form-file-overwrite-project.png (alt: Opening a project in PreForm)

**Adjusting tessellation options for imported CAD files**
When importing 3D models from computer-aided design (CAD) software, you can control the quality at which the model is imported:

- Open PreForm.
- Open the **Preferences** menu.
- Windows: In the menu bar, click **File > Settings > Preferences**.
- MacOS: In the menu bar, click **PreForm > Preferences**.

- Click **Import Model Quality Settings**.
- Adjust the available model quality settings:

| Name | Description | Units | Minimum value | Maximum value |
| --- | --- | --- | --- | --- |
| Chordal Tolerance | Maximum distance between polygons and the original model surface | μm | 1.00 | 100.00 |
| Angle Tolerance | Maximum angle between consecutive polygon edges | degrees | 5 | 40 |

- Click **Apply**. PreForm saves your import quality preferences and the **Preferences** window closes.
- Import a CAD file into PreForm as described above.

### Importing a folder into PreForm

Starting with [PreForm version 3.43](/global/support/PreForm-Release-Notes/), import all compatible models within a folder into the build scene in PreForm.

To import a folder into PreForm:

- [Update PreForm](/global/support/PreForm-Release-Notes/) to version 3.43 or later.

- Click **File > Import Folder**. The **Open File** window opens.

- Select the folder you wish to import into PreForm.

- Click **Select Folder**. PreForm imports all the compatible model files within the folder into the build scene. As FORM files consist of the entire build scene, they are not compatible with the **Import Folder** feature.
	

- PreForm automatically [groups the models](https://support.formlabs.com/s/article/Model-grouping-SLS) together. The model group has the same name as the imported folder.

- If no compatible models are found, PreForm displays the error message **Error Loading Files**.

[IMG] https://formlabs-media.formlabs.com/filer_public/99/d9/99d91b0e-c913-42f0-bc7c-ac0889909d52/preform-import-folder.mp4

[IMG] https://formlabs-media.formlabs.com/filer_public/99/d9/99d91b0e-c913-42f0-bc7c-ac0889909d52/preform-import-folder.mp4

### Importing an assembly into PreForm

Starting with [PreForm version 3.52.0](/global/support/PreForm-Release-Notes/), you can import an assembly and print it either as a single part or as its constituent parts.

> [Warning] **Note:**
> 
> For PreForm to recognize your imported file as an assembly, it must be in a format that supports assemblies, such as STEP, SLDASM, ASM, or IAM. Your modeling software may allow you to export assemblies as a single part in a format such as STL.

To import an assembly into PreForm:

- [Open PreForm](/global/support/Opening-PreForm/).
- In the menu bar, click **File > Open**. The **Open File** window appears.
- Select at least one assembly file. To select multiple assemblies:
- Press and hold the Command key on macOS or the CTRL key on Windows.

- Click **Open**. PreForm recognizes the assembly file and displays the **File contains multiple models** dialog box.
- Select the **Separate models** box to separate the assembly into its constituent models. Otherwise, leave the box unselected.
- Click **OK**. PreForm imports the assembly. If PreForm encounters any issues with the separated models, such as model integrity or scaling issues, it displays the appropriate message.

[IMG] https://formlabs-media.formlabs.com/filer_public/76/e8/76e8c11a-6391-40b3-8051-6d52327ba375/assembly-import-preform-3-52.png (alt: Importing an assembly into PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/76/e8/76e8c11a-6391-40b3-8051-6d52327ba375/assembly-import-preform-3-52.png (alt: Importing an assembly into PreForm)

### Importing a model into a specific build in a project

To import a model and add it to a specific build within a project:

	
- Hover over a project in the **Project** panel. The **Add Models** and **Edit Job Settings** buttons appear.
	
- Click **Add Models**. A window appears.
	
- Select at least one file. To select multiple models:
	
		
- Press and hold the Command key on macOS or the CTRL key on Windows.
	

	
	
- Click **Open**. PreForm switches to the build you selected and the selected models appear.
	
		
- If you selected a FORM file, PreForm adds the models within the file to the build without supports, even if they were present in the original FORM file.

### Compatible file formats

PreForm can open 3D models in following formats:

| Format | Extension |
| --- | --- |
| PreForm jobs | FORM |
| Formlabs print settings | FPS |
| STL files | STL |
| Wavefront OBJ files | OBJ |
| 3MF files | 3MF |
| STEP files | STEP / 			STP / 			STPZ |
| SolidWorks files | SLDPRT / 			SLDASM |
| PTC Creo files | PRT / 			ASM |
| Jupiter Tessellation files | JT |
| CATIA V5 files | CATPart / 			CATProduct |
| Autodesk Inventor files | IPT / 			IAM |
| Rhino 3D files | 3DM |

