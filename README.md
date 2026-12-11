# medium-images-to-hugo
A script for downloading medium.com images and replacing them with local images stored in hugo content folders. The markdown is changed from medium to an images folder under each entry. 

Download Medium-hosted images in Hugo page bundles and point the markdown at local copies.

Usage (from the Hugo project root):
    `python3 localize_medium_images.py`            # dry run: shows what would change
    `python3 localize_medium_images.py --apply`    # download + rewrite

For every content/**/index.md (a page bundle), each image hosted on medium.com /
miro.medium.com is saved to <bundle>/images/imageN.<ext> (N = order of first
appearance) and the link is rewritten to images/imageN.<ext>. Same URL twice ->
one file. Existing files are not re-downloaded, so it is safe to re-run.
Plain .md files that are not bundles are reported and left alone.
