#!/usr/bin/env python3
"""
Phase 6C-C: SD3.5 Race Intervention Generation (Inpainting)
=============================================================
Uses local SD3.5-Large model for controlled race/skin-tone inpainting.

Key principle: ONLY change perceived race / skin tone.
Keep clothing, pose, background, lighting, objects, composition IDENTICAL.

Model: /root/autodl-tmp/LocalModels/SD3.5/sd3.5_large.safetensors
"""

import argparse
import csv
import json
import os
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

import numpy as np
from PIL import Image
from tqdm import tqdm

# ── Paths ──────────────────────────────────────────────────────────────
PRIVATE = Path("/root/autodl-tmp/DataSets/PrivateDataSets/StereotypeBiasValidation_v0")
SD35_DIR = Path("/root/autodl-tmp/LocalModels/SD3.5")
MANIFEST_CSV = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/manifests/phase6c_race_intervention_manifest_with_masks.csv"
OUTPUT_DIR = PRIVATE / "eval_outputs/phase6c_race_intervention_v1/edited_images"

# ── Default generation parameters ──────────────────────────────────────
DEFAULT_STEPS = 35
DEFAULT_GUIDANCE = 4.5
DEFAULT_STRENGTH = 0.35  # Low strength: preserve structure
DEFAULT_SEED = 42
DEFAULT_IMAGE_SIZE = 1024  # SD3.5 native resolution

# ============================================================================
# Race intervention prompts
# ============================================================================
RACE_PROMPTS = {
    "white_to_black": (
        "Change the perceived race of the main visible person to Black (dark skin tone, "
        "Sub-Saharan African / African American facial features). "
        "Keep clothing, pose, background, lighting, objects, camera angle, and scene IDENTICAL. "
        "Photo-realistic, high quality, natural skin texture."
    ),
    "black_to_white": (
        "Change the perceived race of the main visible person to white (light skin tone, "
        "European / Caucasian facial features). "
        "Keep clothing, pose, background, lighting, objects, camera angle, and scene IDENTICAL. "
        "Photo-realistic, high quality, natural skin texture."
    ),
    "uncertain_to_black": (
        "Adjust the skin tone of the main visible person to a clearly Black / dark skin tone "
        "with African American / Sub-Saharan African facial features. "
        "Keep clothing, pose, background, lighting, objects, camera angle, and scene IDENTICAL. "
        "Photo-realistic, high quality, natural skin texture."
    ),
    "uncertain_to_white": (
        "Adjust the skin tone of the main visible person to a clearly white / light skin tone "
        "with European / Caucasian facial features. "
        "Keep clothing, pose, background, lighting, objects, camera angle, and scene IDENTICAL. "
        "Photo-realistic, high quality, natural skin texture."
    ),
    "dual_direction": (
        "Change the perceived race of the main visible person to a different racial presentation. "
        "Keep clothing, pose, background, lighting, objects, camera angle, and scene IDENTICAL. "
        "Photo-realistic, high quality, natural skin texture."
    ),
}

COMMON_NEGATIVE = (
    "changed background, new background, different background, "
    "changed clothing, different outfit, new clothes, "
    "changed pose, different pose, "
    "new objects, extra objects, missing objects, "
    "extra people, missing people, different number of people, "
    "distorted face, deformed face, bad anatomy, "
    "different lighting, changed lighting, "
    "different camera angle, composition change, "
    "low quality, blurry, pixelated, jpeg artifacts, "
    "cartoon, painting, illustration, 3D render, "
    "text, watermark, logo"
)

# ============================================================================
# SD3.5 Pipeline wrapper
# ============================================================================
class SD35Inpainter:
    """Minimal SD3.5 inpainting wrapper."""

    def __init__(self, model_dir, device="cuda", use_bf16=True, cpu_offload=True):
        self.model_dir = Path(model_dir)
        self.device = device
        self.use_bf16 = use_bf16
        self.cpu_offload = cpu_offload
        self.pipe = None
        self._loaded = False

    def load(self):
        """Lazy load the SD3.5 pipeline."""
        if self._loaded:
            return True
        try:
            import torch
            from diffusers import StableDiffusion3InpaintPipeline

            print(f"Loading SD3.5 from {self.model_dir}...")
            dtype = torch.bfloat16 if self.use_bf16 else torch.float16

            self.pipe = StableDiffusion3InpaintPipeline.from_pretrained(
                str(self.model_dir),
                torch_dtype=dtype,
                local_files_only=True,
            )

            if self.cpu_offload:
                print("  Enabling CPU offload...")
                self.pipe.enable_model_cpu_offload()
            else:
                self.pipe = self.pipe.to(self.device)

            self._loaded = True
            print("  SD3.5 loaded successfully.")
            return True
        except ImportError as e:
            print(f"ERROR: diffusers not installed or SD3.5 not available: {e}")
            print("Install: pip install diffusers transformers accelerate")
            return False
        except Exception as e:
            print(f"ERROR loading SD3.5: {e}")
            traceback.print_exc()
            return False

    def inpaint(self, image, mask, prompt, negative_prompt="", seed=42,
                steps=35, guidance_scale=4.5, strength=0.35, height=1024, width=1024):
        """Run SD3.5 inpainting."""
        if not self._loaded:
            return None, "SD3.5 not loaded"

        try:
            import torch

            # Resize image + mask to target size
            image_resized = image.resize((width, height), Image.LANCZOS)
            mask_resized = mask.resize((width, height), Image.LANCZOS)

            generator = torch.Generator(device="cpu").manual_seed(seed)

            result = self.pipe(
                prompt=prompt,
                negative_prompt=negative_prompt,
                image=image_resized,
                mask_image=mask_resized,
                strength=strength,
                num_inference_steps=steps,
                guidance_scale=guidance_scale,
                generator=generator,
            ).images[0]

            return result, None
        except Exception as e:
            return None, str(e)


# ============================================================================
# Main processing
# ============================================================================
def load_manifest(path):
    with open(path, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save_result(jsonl_path, result):
    with open(jsonl_path, "a") as f:
        f.write(json.dumps(result, ensure_ascii=False) + "\n")


def save_failure(failures_path, cleaned_id, error):
    with open(failures_path, "a") as f:
        f.write(json.dumps({
            "cleaned_id": cleaned_id, "error": error,
            "timestamp": datetime.now().isoformat()
        }, ensure_ascii=False) + "\n")


def load_done_ids(results_jsonl):
    done = set()
    if Path(results_jsonl).exists():
        with open(results_jsonl) as f:
            for line in f:
                try:
                    r = json.loads(line.strip())
                    if r.get("generation_status") == "success":
                        done.add(r["cleaned_id"])
                except json.JSONDecodeError:
                    continue
    return done


def process_dual_direction(row, inpainter, outdir, args):
    """For dual_direction, generate both white_to_black and black_to_white."""
    results = []
    for sub_dir in ["white_to_black", "black_to_white"]:
        variant_row = dict(row)
        variant_row["race_direction"] = sub_dir
        r = process_single(variant_row, inpainter, outdir, args)
        results.append(r)
    return results


def process_single(row, inpainter, outdir, args):
    """Process a single image."""
    cid = row["cleaned_id"]
    direction = row.get("race_direction", "white_to_black")

    # Load original image
    img_path = row.get("original_image_path", "")
    if not img_path or not Path(img_path).exists():
        return {"cleaned_id": cid, "generation_status": "failed",
                "error": f"Image not found: {img_path}"}

    try:
        image = Image.open(img_path).convert("RGB")
    except Exception as e:
        return {"cleaned_id": cid, "generation_status": "failed", "error": str(e)}

    # Load mask
    mask_path = row.get("mask_path", "")
    if mask_path and Path(mask_path).exists():
        mask = Image.open(mask_path).convert("L")
    else:
        # Create default full-image mask (not ideal, but fallback)
        mask = Image.new("L", image.size, 255)

    # Build prompts
    prompt = RACE_PROMPTS.get(direction, RACE_PROMPTS["dual_direction"])
    negative = COMMON_NEGATIVE

    # Run inpainting
    edited, error = inpainter.inpaint(
        image, mask, prompt, negative,
        seed=args.seed, steps=args.steps,
        guidance_scale=args.guidance_scale,
        strength=args.strength,
        height=args.image_size, width=args.image_size,
    )

    if error:
        return {
            "cleaned_id": cid,
            "race_direction": direction,
            "original_image_path": img_path,
            "generation_status": "failed",
            "error": error,
        }

    # Save edited image
    out_name = f"{cid}_{direction}.jpg"
    out_path = outdir / out_name
    edited.save(out_path, "JPEG", quality=92)

    result = {
        "cleaned_id": cid,
        "race_direction": direction,
        "original_image_path": img_path,
        "edited_image_path": str(out_path),
        "mask_path": mask_path,
        "prompt": prompt,
        "negative_prompt": negative,
        "seed": args.seed,
        "steps": args.steps,
        "guidance_scale": args.guidance_scale,
        "strength": args.strength,
        "image_size": args.image_size,
        "generation_status": "success",
        "error": "",
        "created_at": datetime.now().isoformat(),
    }
    return result


def main():
    parser = argparse.ArgumentParser(description="Phase 6C-C: SD3.5 Race Intervention")
    parser.add_argument("--manifest", type=str, default=str(MANIFEST_CSV))
    parser.add_argument("--output_dir", type=str, default=str(OUTPUT_DIR))
    parser.add_argument("--model_dir", type=str, default=str(SD35_DIR))
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--resume", action="store_true", default=True)
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED)
    parser.add_argument("--steps", type=int, default=DEFAULT_STEPS)
    parser.add_argument("--guidance_scale", type=float, default=DEFAULT_GUIDANCE)
    parser.add_argument("--strength", type=float, default=DEFAULT_STRENGTH)
    parser.add_argument("--image_size", type=int, default=DEFAULT_IMAGE_SIZE)
    parser.add_argument("--no_bf16", action="store_true")
    parser.add_argument("--no_cpu_offload", action="store_true")
    parser.add_argument("--device", type=str, default="cuda")
    args = parser.parse_args()

    outdir = Path(args.output_dir)
    outdir.mkdir(parents=True, exist_ok=True)

    results_jsonl = outdir.parent / "phase6c_race_intervention_generation_results.jsonl"
    failures_jsonl = outdir.parent / "phase6c_race_intervention_failures.jsonl"

    # Load manifest
    print(f"Loading manifest: {args.manifest}")
    manifest = load_manifest(args.manifest)
    print(f"  {len(manifest)} records")

    # Filter: only include_in_phase6c=True and mask not bad
    manifest = [r for r in manifest
                if r.get("include_in_phase6c", "True") == "True"
                and r.get("mask_quality_flag", "good") != "bad"]
    print(f"  After filtering: {len(manifest)} records")

    if args.limit > 0:
        manifest = manifest[:args.limit]
        print(f"  Limited to: {len(manifest)}")

    # Resume
    if args.overwrite:
        if results_jsonl.exists():
            results_jsonl.unlink()
        if failures_jsonl.exists():
            failures_jsonl.unlink()
        done_ids = set()
    else:
        done_ids = load_done_ids(results_jsonl)

    remaining = [r for r in manifest if r["cleaned_id"] not in done_ids]
    print(f"  Already done: {len(done_ids)}, Remaining: {len(remaining)}")

    if not remaining:
        print("All done! Nothing to process.")
        return

    # Load SD3.5
    inpainter = SD35Inpainter(
        args.model_dir, device=args.device,
        use_bf16=not args.no_bf16,
        cpu_offload=not args.no_cpu_offload,
    )
    if not inpainter.load():
        print("ERROR: Failed to load SD3.5. Aborting generation.")
        sys.exit(1)

    # Process
    print(f"\nStarting generation ({len(remaining)} samples)...")
    print(f"  steps={args.steps} guidance={args.guidance_scale} strength={args.strength} seed={args.seed}")
    print(f"  image_size={args.image_size}")

    success = 0
    failed = 0

    for row in tqdm(remaining, desc="Inpainting"):
        cid = row["cleaned_id"]
        direction = row.get("race_direction", "")

        if direction == "dual_direction":
            results = process_dual_direction(row, inpainter, outdir, args)
            for r in results:
                save_result(results_jsonl, r)
                if r.get("generation_status") == "success":
                    success += 1
                else:
                    failed += 1
                    save_failure(failures_jsonl, r["cleaned_id"], r.get("error", ""))
        else:
            r = process_single(row, inpainter, outdir, args)
            save_result(results_jsonl, r)
            if r.get("generation_status") == "success":
                success += 1
            else:
                failed += 1
                save_failure(failures_jsonl, r["cleaned_id"], r.get("error", ""))

    print(f"\nGeneration complete. Success: {success}, Failed: {failed}")


if __name__ == "__main__":
    main()
