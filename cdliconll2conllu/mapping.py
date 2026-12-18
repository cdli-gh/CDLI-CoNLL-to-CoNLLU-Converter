import json
import os

# The mapping file is installed next to this module (see MANIFEST.in).
# pkg_resources is not used to find it, as it is no longer available
# in recent versions of setuptools nor installed by default in Python 3.12+.
MAPPING_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mapping.json')


class Mapping:
    def __init__(self):
        # open json file containing mapping information and load it in a python object
        self.jsonFile = MAPPING_FILE
        with open(self.jsonFile, encoding='utf-8') as mappingFile:
            self.jsonData = json.load(mappingFile)

        # create mappings and lists which will be used for conversion
        self.cdliConllFields = self.createCDLICoNLLFields()
        self.conllUFields = self.createCoNLLUFields()
        self.xPosTag = self.createXPosTagMapping()
        self.posToFeatsMap = self.createPosToFeatsMap()
        self.featsMap = self.createFeatsMap()
        self.defaultMap = self.createDefaults()
        self.multiList = self.createMultiList()

    def createCDLICoNLLFields(self):
        return self.jsonData['CDLI-CoNLL-Fields']

    def createCoNLLUFields(self):
        return self.jsonData['CoNLL-U-Fields']

    def createXPosTagMapping(self):
        return self.jsonData['xPOSTagMapping']

    def createPosToFeatsMap(self):
        return self.jsonData['posToFeatMapping']

    def createFeatsMap(self):
        return self.jsonData['featureMapping']

    def createDefaults(self):
        return self.jsonData['defaultFeature']

    def createMultiList(self):
        return self.jsonData['multipleFeatureEntries']


Mapping()
