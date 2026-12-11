# Advanced tips for printing with Silicone 40A Resin

URL: https://formlabs.com/global/support/Advanced-tips-for-printing-with-Silicone-40A-Resin/
Descripción SEO: The wide range of applications for Silicone 40A Resin means that you may need to use a variety of techniques when printing with the material. As you become more proficient, consider adding these advanced techniques to your workflow.
Tipo: support
Consultado: 2026-12-03


Silicone 40A Resin is a pure silicone without added monomer or acrylate, which combines the material properties of cast silicone with the benefits of 3D printing. Printing with Silicone 40A Resin eliminates the need for tooling and labor-intensive casting processes, enabling you to produce custom silicone parts with isotropic properties and complex geometries that aren’t possible with casting or molding.
Silicone 40A Resin is a cost and time-effective solution for fabricating functional prototypes, validation units, tooling, and small batches of silicone parts. This wide range of applications means that you may need to use a variety of techniques when printing with Silicone 40A Resin. As you become more proficient, consider adding these advanced techniques to your workflow.

### Reducing touchpoint size

PreForm’s default touchpoint size for Silicone 40A Resin is 0.5 mm. If your model is self-supporting, thick-walled, or otherwise robust, consider [reducing the touchpoint size](/global/support/Advanced-Support-Structure-Settings/#touch-point-size) to 0.4 mm for easier support removal and smoother part surfaces.

If your models need to be oriented such that their cross-sectional areas expand over the course of the print, do not reduce the support touchpoint size.

[IMG] https://formlabs-media.formlabs.com/filer_public/ee/04/ee04b793-44ee-4875-bd76-2997cc58251d/silicone-40a-touchpoint-size.jpg (alt: Reducing touchpoint size in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/ee/04/ee04b793-44ee-4875-bd76-2997cc58251d/silicone-40a-touchpoint-size.jpg (alt: Reducing touchpoint size in PreForm)

### Removing excess supports in PreForm

When you generate supports with the **Auto-Generate All** or **One-Click Print** features in PreForm, PreForm often adds supports to vertical or steep surfaces to ensure that your models are fully and robustly supported. If your models have thick walls, internal trussing, or otherwise solid geometric support (e.g., a cylinder), many of these touchpoints can be removed without causing a print failure. Use PreForm’s [manual support editing options](/global/support/Advanced-Support-Structure-Settings/#edit-manually) to remove touchpoints from a model.

[IMG] https://formlabs-media.formlabs.com/filer_public/a8/0d/a80d3180-9ab3-40ed-8e3e-f9f6b3eaad45/silicone-40a-remove-supports-1.jpg (alt: Selecting supports in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/a8/0d/a80d3180-9ab3-40ed-8e3e-f9f6b3eaad45/silicone-40a-remove-supports-1.jpg (alt: Selecting supports in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/bb/d3/bbd3fdec-adc3-4d02-8ed1-08466fffd3be/silicone-40a-remove-supports-2.jpg (alt: Deleting supports in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/bb/d3/bbd3fdec-adc3-4d02-8ed1-08466fffd3be/silicone-40a-remove-supports-2.jpg (alt: Deleting supports in PreForm)

### Avoiding internal supports

Internal supports are any supports with both ends touching the model, instead of one end connecting to the raft. They can be useful when securing overhangs and other hard-to-reach minima, but are hard to remove and can disrupt the intended functionality of your printed parts. If internal supports are making your printed parts difficult to post-process or use, [reorient your models in PreForm](/global/support/Moving-and-rotating-a-model-in-PreForm/) to reduce or eliminate the need for internal supports.

If your models cannot be oriented to avoid internal supports, consider [disabling internal supports](/global/support/Advanced-Support-Structure-Settings/#internal-supports) when automatically generating supports or adding supports manually. If you’ve already placed support touchpoints, use PreForm’s [manual support editing options](/global/support/Advanced-Support-Structure-Settings/#edit-manually) to remove touchpoints from a model.

[IMG] https://formlabs-media.formlabs.com/filer_public/4d/5f/4d5f9531-295c-46ed-9e8a-0d076c9ce0b8/silicone-40a-internal-supports-1.jpg (alt: Disabling internal support generationin PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/4d/5f/4d5f9531-295c-46ed-9e8a-0d076c9ce0b8/silicone-40a-internal-supports-1.jpg (alt: Disabling internal support generationin PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/14/35/14352110-de98-4b12-a918-e3f0ac6a176f/silicone-40a-internal-supports-2.jpg (alt: Disabling internal support generationin PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/14/35/14352110-de98-4b12-a918-e3f0ac6a176f/silicone-40a-internal-supports-2.jpg (alt: Disabling internal support generationin PreForm)

### Handling overhangs and cups

Orienting and supporting a model often comes with tradeoffs. A common example is between cups and overhangs. "[Cups](/global/support/Preventing-suction-cups-in-PreForm/)" refer to hollow volumes or cavities in a model. Air becomes trapped between the part and the resin tank as the build platform lowers, and the resulting suction applies forces to the part. An [overhang](/global/support/Model-Orientation/#overhangs) is any part of a model that extends outward and is not supported by the previously-printed layers. If your model has cups, tilting the model to eliminate the suction effect often leads to more overhanging features.

[IMG] https://formlabs-media.formlabs.com/filer_public/41/bf/41bfc0d2-1dd1-480e-9524-29ed72b8905f/silicone-40a-cups.jpg (alt: Cup detection notification in PreForm)

[IMG] https://formlabs-media.formlabs.com/filer_public/41/bf/41bfc0d2-1dd1-480e-9524-29ed72b8905f/silicone-40a-cups.jpg (alt: Cup detection notification in PreForm)

Normally, best practice would be to orient the model to avoid cupping and add touchpoints to fully support the resulting overhang. However, for Silicone 40A Resin, this recommendation is reversed: orient your models with cupping rather than causing overhangs farther away from the build platform. Silicone 40A Resin is able to handle cupping well due to its high tear strength and elongation at break but overhangs can shift while printing, leading to [delamination](/global/support/Troubleshooting-issues-with-parts-printed-in-Silicone-40A-Resin/#delamination).

[IMG] https://formlabs-media.formlabs.com/filer_public/28/15/2815dd52-731b-43a4-bbda-efbde6741b8b/silicone-40a-cup-orientation-1.jpeg — Original model with no supports (alt: Model with cup in PreForm with no supports)

[IMG] https://formlabs-media.formlabs.com/filer_public/28/15/2815dd52-731b-43a4-bbda-efbde6741b8b/silicone-40a-cup-orientation-1.jpeg — Original model with no supports (alt: Model with cup in PreForm with no supports)

[IMG] https://formlabs-media.formlabs.com/filer_public/c5/ab/c5ab67c6-5b00-410b-95e9-84e1724b2eb0/silicone-40a-cup-orientation-2.jpeg — Model oriented with its opening facing the build platform to avoid cupping. Note that the closed end of the model causes an overhang far from the build platform, requiring significant internal supports. (alt: Model oriented in PreForm with its opening facing the build platform to avoid cupping)

[IMG] https://formlabs-media.formlabs.com/filer_public/c5/ab/c5ab67c6-5b00-410b-95e9-84e1724b2eb0/silicone-40a-cup-orientation-2.jpeg — Model oriented with its opening facing the build platform to avoid cupping. Note that the closed end of the model causes an overhang far from the build platform, requiring significant internal supports. (alt: Model oriented in PreForm with its opening facing the build platform to avoid cupping)

[IMG] https://formlabs-media.formlabs.com/filer_public/2a/df/2adf8737-e479-4962-a97e-0379e82ab78e/silicone-40a-cup-orientation-3.jpeg — Model oriented with its opening facing away from the build platform. This causes a cupping notification in PreForm, but reduces the size of the support structure and the likelihood of a print failure. (alt: Model oriented in PreForm with its opening facing away from the build platform)

[IMG] https://formlabs-media.formlabs.com/filer_public/2a/df/2adf8737-e479-4962-a97e-0379e82ab78e/silicone-40a-cup-orientation-3.jpeg — Model oriented with its opening facing away from the build platform. This causes a cupping notification in PreForm, but reduces the size of the support structure and the likelihood of a print failure. (alt: Model oriented in PreForm with its opening facing away from the build platform)
