"""Links from cited code to the hosting site, only for commits that exist there."""


class SourceLinks:
    def __init__(self, target):
        self.web_url = target.get("web_url")
        pushed = {target["head_sha"]} if target.get("head_on_remote") else set()
        self.public = {target["merge_base"], target["base_sha"]} | pushed

    def code(self, sha, path, first, last):
        """GitHub blob URL for the lines, or None when the commit may not be pushed."""
        if not self.web_url or sha not in self.public:
            return None
        return f"{self.web_url}/blob/{sha}/{path}#L{first}-L{last}"
