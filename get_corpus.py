from huggingface_hub import hf_hub_download

HF_TOKEN = ''

repo_id = 'NLP-KD-Lab-TDTU/ViLegalData'
filename = "Law.json"

file_path = hf_hub_download(
    repo_id=repo_id,
    filename=filename,
    repo_type='dataset',
    token=HF_TOKEN,
    local_dir='./corpus/'
)