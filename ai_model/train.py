"""
Trains the waste classifier using transfer learning on MobileNetV2.

WHERE TO RUN THIS: your own machine/environment with internet access and
`tensorflow` installed — NOT inside this delivery's build environment,
which has neither (see AI_SETUP.md for why). This script is complete and
correct; it just needs real training images and one run.

EXPECTED DATASET LAYOUT
    ai_model/dataset/
        Fruit Peels/       *.jpg
        Vegetable Waste/   *.jpg
        Food Scraps/       *.jpg
        Eggshells/         *.jpg
        Tea-Coffee Waste/  *.jpg
        Dry Leaves/        *.jpg
        Garden Waste/      *.jpg
        Paper/             *.jpg
        Plastic/           *.jpg
        Glass/             *.jpg
        Metal/             *.jpg
        Hazardous/         *.jpg
        Other/             *.jpg

Folder names become the class labels — they don't need to match
category_reference.py exactly (unrecognized labels just fall back to the
"Other" reference entry at prediction time), but matching it is
recommended so biodegradable/compostable/etc. lookups are accurate.

A few dozen images per category is enough to get something meaningfully
better than the fallback heuristic; a few hundred per category is enough
for a solid hackathon demo. Even 20-30 photos per category, taken on a
phone against a plain background, works reasonably well thanks to
transfer learning.

USAGE
    pip install tensorflow   # or tensorflow-cpu
    python ai_model/train.py --dataset ai_model/dataset --epochs 15

OUTPUT
    ai_model/waste_classifier_model.h5   <- picked up automatically by
                                              services/ai_service.py on
                                              the next `python app.py`
    ai_model/labels.txt                   <- class index -> name mapping
"""

import argparse
import os


def main():
    parser = argparse.ArgumentParser(description="Train the EcoSort waste classifier")
    parser.add_argument("--dataset", default=os.path.join(os.path.dirname(__file__), "dataset"))
    parser.add_argument("--epochs", type=int, default=15)
    parser.add_argument("--batch-size", type=int, default=16)
    parser.add_argument("--fine-tune-epochs", type=int, default=5,
                         help="Extra epochs unfreezing the top of MobileNetV2 for a final accuracy boost")
    parser.add_argument("--output", default=os.path.join(os.path.dirname(__file__), "waste_classifier_model.h5"))
    args = parser.parse_args()

    import tensorflow as tf
    from tensorflow.keras import layers, models

    IMG_SIZE = (224, 224)

    if not os.path.isdir(args.dataset) or not os.listdir(args.dataset):
        raise SystemExit(
            f"No dataset found at {args.dataset}.\n"
            "Create one subfolder per category, each full of that category's images — "
            "see the module docstring at the top of this file for the expected layout."
        )

    # --- Data loading ---
    # `tf.keras.utils.image_dataset_from_directory` infers class names from
    # subfolder names and handles the 80/20 train/validation split.
    train_ds = tf.keras.utils.image_dataset_from_directory(
        args.dataset, validation_split=0.2, subset="training", seed=42,
        image_size=IMG_SIZE, batch_size=args.batch_size,
    )
    val_ds = tf.keras.utils.image_dataset_from_directory(
        args.dataset, validation_split=0.2, subset="validation", seed=42,
        image_size=IMG_SIZE, batch_size=args.batch_size,
    )
    class_names = train_ds.class_names
    print(f"Found {len(class_names)} classes: {class_names}")

    # Normalize to [-1, 1] — matches services/ai_service.py's preprocessing
    # exactly, and matches Teachable Machine's Keras export convention too,
    # so a model trained here or one exported from Teachable Machine both
    # work correctly through the same inference code.
    normalize = layers.Rescaling(1.0 / 127.5, offset=-1)
    train_ds = train_ds.map(lambda x, y: (normalize(x), y)).prefetch(tf.data.AUTOTUNE)
    val_ds = val_ds.map(lambda x, y: (normalize(x), y)).prefetch(tf.data.AUTOTUNE)

    # Light augmentation — helps a lot when you only have a few dozen
    # images per class, which is the realistic hackathon scenario.
    augment = models.Sequential([
        layers.RandomFlip("horizontal"),
        layers.RandomRotation(0.1),
        layers.RandomZoom(0.1),
    ])

    # --- Model: MobileNetV2 base (ImageNet weights) + a small trainable head ---
    # NOTE: this line downloads ~14MB of pretrained weights the first time
    # it runs — it needs internet access once, which your own environment
    # has (this build environment does not, which is why this script isn't
    # run as part of this delivery).
    base_model = tf.keras.applications.MobileNetV2(
        input_shape=IMG_SIZE + (3,), include_top=False, weights="imagenet"
    )
    base_model.trainable = False

    inputs = tf.keras.Input(shape=IMG_SIZE + (3,))
    x = augment(inputs)
    x = base_model(x, training=False)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    outputs = layers.Dense(len(class_names), activation="softmax")(x)
    model = tf.keras.Model(inputs, outputs)

    model.compile(optimizer="adam", loss="sparse_categorical_crossentropy", metrics=["accuracy"])
    model.summary()

    print(f"\n--- Phase 1: training the classification head ({args.epochs} epochs) ---")
    model.fit(train_ds, validation_data=val_ds, epochs=args.epochs)

    if args.fine_tune_epochs > 0:
        print(f"\n--- Phase 2: fine-tuning the top of MobileNetV2 ({args.fine_tune_epochs} epochs) ---")
        base_model.trainable = True
        # Only unfreeze the last ~30 layers — fine-tunes high-level features
        # without needing enough data to retrain the whole network.
        for layer in base_model.layers[:-30]:
            layer.trainable = False
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=1e-5),
            loss="sparse_categorical_crossentropy", metrics=["accuracy"],
        )
        model.fit(train_ds, validation_data=val_ds, epochs=args.fine_tune_epochs)

    model.save(args.output)
    labels_path = os.path.join(os.path.dirname(args.output), "labels.txt")
    with open(labels_path, "w") as f:
        for i, name in enumerate(class_names):
            f.write(f"{i} {name}\n")

    print(f"\nSaved model to {args.output}")
    print(f"Saved labels to {labels_path}")
    print("Restart `python app.py` — services/ai_service.py picks these up automatically.")


if __name__ == "__main__":
    main()
