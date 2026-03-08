def setup_custom_styles(self):
    """Setup custom styles for the PDF"""
    # RETURN IMMEDIATELY if Title already exists
    if "Title" in self.styles:
        return
    
    # Only add styles if they don't exist
    if "Title" not in self.styles:
        self.styles.add(ParagraphStyle(
            name="Title",
            parent=self.styles["Heading1"],
            fontSize=24,
            spaceAfter=30
        ))
    
    # ... same for other styles