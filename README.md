# AgroCare India
Python school project supporting SDG 2 (Zero Hunger) and SDG 15 (Life on Land) through early plant checks and informed care.

## Cloud launch
Put the extracted files at the root of one GitHub repository. On https://share.streamlit.io choose the repository, its main branch and app.py. Use Python 3.12. The app needs outbound HTTPS for public model weights on first scan. No API key. Camera use requires browser permission and HTTPS or localhost. Upload works without a camera.

## Classroom walkthrough
Enter a nickname and region, select current conditions, then Example. Compare general plant suggestions with the known tomato label. Check the specialist result. Choose a ribbon under 2.5 cm and Neither dominates to see loam. Ask “Can it spread?” and download the care plan. Use By hand for a rose with white powder. Reset in the sidebar.

## Local development
Run python -m pip install -r requirements.txt then python -m streamlit run app.py. Run python test_app.py for checks including the online sample.

## How it works
- [Quantized CLIP](https://huggingface.co/Xenova/clip-vit-base-patch32) ranks 83 plant descriptions and 9 visual signs against the image. The descriptions include two sunflower entries. Candidate ranking is experimental. For unknown plants, similar species, poor lighting or a single detached leaf it may be wrong. Verify the plant manually.
- [PlantVillage specialist](https://huggingface.co/imaflower/plantvillage-mobilenetv3) predicts 15 classes for tomato, potato and bell pepper. A model score of 0.65 is a display heuristic, not a validated threshold. This closed classifier can assign unrelated photos to known classes. Use only on matching crops. The [example image](https://github.com/spMohanty/PlantVillage-Dataset) is from PlantVillage and may overlap training data. No independent validation or new model training is claimed.
- Models download to temporary storage and run on the app server. The app does not send user photos to the model host. Chat is a keyword guide, not a generative AI. Regional guidance uses selected conditions, without weather or geolocation services. Soil texture is an approximation using the [USDA texture-by-feel approach](https://www.nrcs.usda.gov/sites/default/files/2023-10/SOIL_QUALITY_SITE_ASSESSMENT_CARD.pdf). It cannot establish pH, nutrients or Indian soil group. Use a local soil test for decisions.
- For optional regeneration of vectors.txt only, install tokenizers==0.21.4 and place tokenizer.json and onnx/text_model_quantized.onnx from the CLIP repository directly in models/. Run python build_vectors.py after changing the ordered plant or symptom list. Keep symptom prompts aligned with guide.py. The deployed app uses the supplied vectors.
