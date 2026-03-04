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

    def element_string(self, element):
        return ElementTree.tostring(element).decode().replace(" />", "></a>")

    def on_page_content(self, html, page, config, files):
        p_external_link = re.compile('<a (.*?)>(.*?)<\/a>')
        return p_external_link.sub(self.repl_external_link, html)

    def repl_external_link(self, match):
        raw_tag = match.group(0)

        element = None
        try:
            element = ElementTree.fromstring(raw_tag)
        except ElementTree.ParseError:
            return raw_tag
        
        href = element.attrib.get("href", "").lower()

        # Do not modify ignored urls
        if href in self.config['ignore_list']:
            return self.element_string(element)

        # mailto doesn't get any parameters
        if href.startswith("mailto:"):
            if self.config['enable_mail']:
                element.text += f"\xa0{self.config["icon_mail"]}"
            return self.element_string(element)

        if not self.config["enable_external_link"]:
            return self.element_string(element)

        if not href and not element.text:
            # print(self.element_string(element))
            return self.element_string(element)

        # Bail on every URL that isn't the HTTP(S) protocol
        if not href.startswith("http"):
            return self.element_string(element)

        # And and/or update element attributes
        for key, value in self.config["external_link_parameters"].items():
            element.attrib[key] = value

        # Do not add icon if the content contains an <img> tag
        if element.findall("img"):
            return self.element_string(element)

        icon_target = element
        if not element.text:
            try:
                icon_target = [x for x in list(element.iter())[1:] if x.text][0]
            except:
                icon_target.text = ""
        icon_target.text += f"\xa0{self.config["icon_external_link"]}"

        return self.element_string(element)
