# Hollowing models in PreForm

URL: https://formlabs.com/global/support/Hollowing-models-in-PreForm/
Descripción SEO: Printing a model as a hollow object conserves material and decreases print time, but it can also be a functional requirement. Starting with PreForm 3.41.0, you can hollow your models in PreForm.
Tipo: support
Consultado: 2026-12-03


Printing a model as a hollow object conserves material and decreases print time, but it can also be a functional requirement. Starting with PreForm 3.41.0, you can hollow your models in PreForm.

The hollowing operation is based on the topology of the model. If your model is a union of multiple smaller pieces rather than a single defined body, PreForm hollows each piece, which may lead to unexpected results.

When hollowing a model, [add drainage holes](/global/support/Adding-holes-to-models-in-PreForm/) to prevent suction cups (SLA) and to prevent material from becoming trapped inside the part (SLA and SLS).

Check the design specifications for 3D models for your printer to find requirements for minimum supported wall thickness.

> [Warning] **Tip:**
> 
> Starting with PreForm 3.65.0, model edits such as labels, drilled holes, textures, and hollowing operations now appear as individual, named entries in the model list. You can select, adjust, or delete each edit directly rather than having it baked permanently into the mesh. Reordering model edits also changes the order in which they are applied.

### Hollowing models in PreForm

[IMG] https://formlabs-media.formlabs.com/filer_public/69/7d/697d56f3-c74e-4dd6-984e-aa40e9e3fb92/hollow-2-pf-3-41.png (alt: Preparing to hollow a model in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/69/7d/697d56f3-c74e-4dd6-984e-aa40e9e3fb92/hollow-2-pf-3-41.png (alt: Preparing to hollow a model in PreForm)

To hollow models using the **Hollow** tool:

	
- Click **Hollow** on the toolbar to the left of the 3D scene. The **Hollow** panel appears.
	
- Set your desired **Wall Thickness**. Model regions thinner than twice the selected **Wall Thickness** will not be hollowed.
	
- Use the **Feature Size** and **Accuracy** parameters to set the level of detail for the inner surface of the hollowed model.
	
		
- **Feature Size**: Reducing it smooths internal surfaces, but PreForm may take longer to hollow the model and generate a larger FORM file.
		
- **Accuracy**: How closely internal features match outer features depending on **Wall Thickness**. Increasing **Accuracy** improves the quality of the internal surfaces of the hollowed model, but it may take longer to hollow the model.

[IMG] https://formlabs-media.formlabs.com/filer_public/53/5d/535d5a60-8b78-408b-b2e9-8c2fb2b1bbec/model-hollowed-default.png (alt: A model hollowed using the default settings)

[IMG] https://formlabs-media.formlabs.com/filer_public/53/5d/535d5a60-8b78-408b-b2e9-8c2fb2b1bbec/model-hollowed-default.png (alt: A model hollowed using the default settings)

[IMG] https://formlabs-media.formlabs.com/filer_public/54/40/5440e9b8-da3a-4309-8d84-e8508c2ca077/model-decreased-feature-increased-accuracy.png (alt: A model hollowed with high inner surface detail.)

[IMG] https://formlabs-media.formlabs.com/filer_public/54/40/5440e9b8-da3a-4309-8d84-e8508c2ca077/model-decreased-feature-increased-accuracy.png (alt: A model hollowed with high inner surface detail.)

- To hollow all open models, ensure that no models are selected and click **Hollow All**. 
- Select one or more models and click **Hollow Selected** to hollow only the selected models.
- Click **Reset All** or **Reset Selected** to restore the original models.

[IMG] https://formlabs-media.formlabs.com/filer_public/6e/11/6e110f86-2735-4842-aa5a-a307d32138bf/hollow-4-pf-3-41.png (alt: Model hollowed using PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/6e/11/6e110f86-2735-4842-aa5a-a307d32138bf/hollow-4-pf-3-41.png (alt: Model hollowed using PreForm)
