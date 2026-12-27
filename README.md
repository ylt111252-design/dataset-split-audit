**English** · [中文](README.zh-CN.md) · [Bahasa Melayu](README.ms.md)

# Dataset split audit

Can the same image appear in training and validation under different names? This small Python command checks the file contents. It works locally, without installing dependencies or extracting ZIPs.

## Try it in 10 seconds

```sh
python audit.py --demo
```

The demo makes three one-pixel images. Green appears on both sides with different names. Blue has two copies in validation. The validation set therefore has two distinct images, one seen in training. The reported overlap is **50%**.

| Image | Training | Validation |
| --- | --- | --- |
| Red | red.bmp | — |
| Green | green.bmp | renamed.bmp |
| Blue | — | blue.bmp, blue_copy.bmp |

## Check your own data

Use Python 3.10+ and two local paths. Each can be a folder or a trusted ZIP. The program reads image files in chunks and prints aggregate JSON. It leaves the inputs unchanged and prints no filenames, paths or digests in the report.

```sh
python audit.py ./train ./validation.zip --fail-on-overlap
python -m unittest -v
```

The optional flag returns exit code 1 if the sets overlap. Bad or empty inputs return 2. The denominator is the number of distinct validation files by content. Re-encoded photos, crops and related samples can still cross sets. Check source groups separately before training.

## Why I check this

In a follow-up review of an image classification project, I found that validation images could also occur in the training archive. This standalone portfolio example illustrates that check with synthetic inputs. The coursework, dataset and model stay separate.
