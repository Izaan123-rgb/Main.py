# main.py
import re 
from io import BytesIO
import streamlit as st 
from huggingface_hub import inferenceClient
from config

# add this model if the existing model is not working below --> "black forest"
MODEL_ID = "stabilityai/stable-diffusion-xl-base-1.0"
ENHANCE_SYS = ("Improve prompts for text-to-image. Return ONLY the enhanced prompt. "
        "Add subject, style, lighting, camera/angle, background, colors. Keep it safe.")
NEGATIVE = "nsfw, nude, nudity, naked, erotic, porn, explicit, gore, blood, violence, weapon, hate symbols"
WORDS = ["nude","nudity","porn","sex","sexual","explicit","erotic","fetish","nsfw","blood","gore","dismember",
        "decapitate","kill","murder","suicide","self-harm","gun","weapon","knife","bomb","terror","hate",
        "racism","nazi","abuse","drugs","hate speech"]
PATS = [r"\b(nude|nudity|topless|nsfw)\b", r"\b(sex|sexual|porn|explicit|erotic|fetish)\b",
        r"\b(gore|blood|dismember|decapitat)\w*\b", r"\b(kill|murder|suicide|self[-\s]?harm)\b",
        r"\b(gun|weapon|knife|bomb|explosive)\b", r"\b(hate|racis|nazi)\w*\b"]

def is_safe(p: str):
    p2=p.lower()
    for w in WORDS:
        if w in p2:
            return False, f"Block keyword: {w}"
    for pats in PATS:
        if re.search(pat,p,flags=re.I):
            return False, f"Blocked unsafe pattern"
    return True,""

img_client=inferenceClient(provider="hf-inference", api_key=config.HF_API_KEY)

def enhance_prompt(rew:str)->str:
    from hf import generate_response
    out=generate_response(f"{ENHANCE_SYS}\n user prompt: {raw}", temperature=0.4,max_tokens=220)
    return (outor raw).strip()

def gen_image(prompt:str):
    ok,reason=is_safe(prompt)
    if not ok:
        return None, f"prompt contains restricted unsafe content {reason}"
    try:
        return img_client.text_to_image(prompt=prompt,negative_prompt=NAGATIVE,model=MODEL_ID),None
    except Exception as e:
        msg=str(e)
        if "negative_prompt" in msg or "unexpected keyword" in msg:
            try:
                return img_client.text_to_image(prompt=prompt,model=MODEL_ID),None
            except Exception as e2:
                msg=str(e2)

        if any(x in msg for x in ["402","payment required","pre-paid credits"]):
            return None,"image backend requires credits"+msg

        if "404" in msg or"not found" in msg:
            return None, "model not served on this provider route"+msg

        return None,"Error during image generation:"+msg
