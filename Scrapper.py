import os
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserIconView
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.core.window import Window

# Optional: Set fixed window size
Window.size = (800, 600)

# Function to scrape directory structure
def scrape_directory(path):
    tree = {}
    for root, dirs, files in os.walk(path):
        rel_path = os.path.relpath(root, path)
        node = tree
        if rel_path != '.':
            for part in rel_path.split(os.sep):
                node = node.setdefault(part, {})
        for file in files:
            node[file] = None
    return tree

# Main GUI layout
class ScraperLayout(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(orientation='vertical', spacing=10, padding=10, **kwargs)

        self.title_label = Label(
            text="📂 Directory Scraper", font_size='24sp',
            size_hint=(1, 0.1), bold=True
        )
        self.add_widget(self.title_label)

        self.choose_button = Button(
            text="Choose Directory", size_hint=(1, 0.1),
            background_color=(0.2, 0.6, 0.9, 1), font_size='18sp'
        )
        self.choose_button.bind(on_press=self.open_filechooser)
        self.add_widget(self.choose_button)

        # Scrollable output area
        self.output_box = BoxLayout(orientation='vertical', size_hint=(1, 0.8))
        self.output_scroll = ScrollView(size_hint=(1, 1))
        self.output_text = TextInput(readonly=True, font_size='14sp',
                                     background_color=(0.95, 0.95, 0.95, 1),
                                     foreground_color=(0, 0, 0, 1),
                                     padding=(10, 10), size_hint_y=None)
        self.output_text.bind(minimum_height=self.output_text.setter('height'))
        self.output_scroll.add_widget(self.output_text)
        self.output_box.add_widget(self.output_scroll)
        self.add_widget(self.output_box)

    def open_filechooser(self, instance):
        filechooser = FileChooserIconView(path='/', dirselect=True)
        popup = Popup(title="Select Directory", content=filechooser, size_hint=(0.9, 0.9))

        def on_selection(*args):
            if filechooser.selection:
                selected_path = filechooser.selection[0]
                popup.dismiss()
                self.output_text.text = f"Scraping: {selected_path}...\n\n"
                tree = scrape_directory(selected_path)
                self.display_tree(tree)

        filechooser.bind(on_submit=on_selection)
        popup.open()

    def display_tree(self, tree, indent=0):
        def walk(node, prefix=""):
            lines = []
            for key, value in node.items():
                if value is None:
                    lines.append(f"{prefix}- {key}")
                else:
                    lines.append(f"{prefix}+ {key}/")
                    lines.extend(walk(value, prefix + "  "))
            return lines

        structure_text = "\n".join(walk(tree))
        self.output_text.text += structure_text

# App class
class DirectoryScraperApp(App):
    def build(self):
        return ScraperLayout()

if __name__ == '__main__':
    DirectoryScraperApp().run()
