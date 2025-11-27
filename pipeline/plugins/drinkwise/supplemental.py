from typing import Dict, Any, List

from core.utils.image_loader import ImageInput
from core.forensics.provenance import compute_provenance
from .schema import RequestModel, ArticleImage


def _resolve_images(
    request: RequestModel, vision_result: Dict[str, Any]
) -> List[ImageInput]:
    """
    Build a list of ImageInput objects either from the explicit request.images
    or, if none are provided, from the image_urls discovered in visual.analyze.
    """
    inputs: List[ImageInput] = []

    # 1) Prefer explicitly provided images (if any)
    if request.images:
        for img in request.images:
            inputs.append(
                ImageInput(
                    id=img.id,
                    url=str(img.url) if img.url else None,
                    b64=img.b64,
                )
            )
        return inputs

    # 2) Fallback to URLs surfaced by the vision stage
    image_urls = vision_result.get("image_urls") or []
    for idx, url in enumerate(image_urls):
        inputs.append(
            ImageInput(
                id=f"img_{idx}",
                url=str(url),
                b64=None,
            )
        )

    return inputs


def run(request: RequestModel, vision_result: Dict[str, Any]) -> Dict[str, Any]:
    per_image = []
    image_inputs = _resolve_images(request, vision_result)

    for img in image_inputs:
        prov = compute_provenance(img)
        per_image.append({"image_id": img.id, "provenance": prov})

    return {"per_image": per_image}
