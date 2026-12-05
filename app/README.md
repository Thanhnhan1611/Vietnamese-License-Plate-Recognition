# Streamlit demo

Install optional packages with `pip install -e ".[app,vision,ocr]"`, place a compatible license-plate detector checkpoint at `models/detection/best.pt`, then run:

```bash
streamlit run app/streamlit_app.py
```

The first OCR initialization may download model files. Review the OCR package's model/license terms and avoid sending private images to third-party services.
