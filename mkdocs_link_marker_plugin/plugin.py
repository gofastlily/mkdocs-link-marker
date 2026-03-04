import re

from xml.etree import ElementTree

from mkdocs.config import config_options
from mkdocs.plugins import BasePlugin


class LinkMarkerPlugin(BasePlugin):
    config_scheme = (
        ('enable_external_link', config_options.Type(bool, default=True)),
        ('icon_external_link', config_options.Type(str, default='⧉')),

        ('enable_mail', config_options.Type(bool, default=True)),
        ('icon_mail', config_options.Type(str, default='✉')),

        ('external_link_parameters', config_options.Type(dict, default={})),
        ('external_mail_parameters', config_options.Type(dict, default={})),

        ('ignore_list', config_options.Type(list, default=[])),
    )

    def __init__(self):
        self.enabled = True

    def on_page_content(self, html, page, config, files):
        p_external_link = re.compile('<a (.*?)>(.+?)<\/a>')
        return p_external_link.sub(self.repl_external_link, html)

    def repl_external_link(self, match):
        raw_tag = match.group(0)

        element = None
        try:
            element = ElementTree.fromstring(raw_tag)
        except ElementTree.ParseError:
            print(raw_tag)
            return raw_tag
        
        href = element.attrib.get("href").lower()

        # Do not modify ignored urls
        if href in self.config['ignore_list']:
            return ElementTree.tostring(element).decode()

        # mailto doesn't get any parameters
        if href.startswith("mailto:"):
            if self.config['enable_mail']:
                element.text += f"\xa0{self.config["icon_mail"]}"
            return ElementTree.tostring(element).decode()

        if not self.config["enable_external_link"]:
            return ElementTree.tostring(element).decode()

        # Bail on every URL that isn't the HTTP(S) protocol
        if not href.startswith("http"):
            return ElementTree.tostring(element).decode()

        # And and/or update element attributes
        for key, value in self.config["external_link_parameters"].items():
            element.attrib[key] = value

        # Do not add icon if the content contains an <img> tag
        if element.findall("img"):
            return ElementTree.tostring(element).decode()

        element.text += f"\xa0{self.config["icon_external_link"]}"
        return ElementTree.tostring(element).decode()
