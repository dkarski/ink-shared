"""Copy to your app's scripts/ and edit. See "Ink Tools" in the Ink Shared README."""
APP = 'com.example.app.test'  # must end in .test; its data is cleared before every shot

SHOTS = [
    dict(name='01-home'),
    dict(name='02-settings', steps=[lambda ui: ui.tap('Settings')]),
]
