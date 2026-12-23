from rest_framework import serializers
from rest_framework.validators import UniqueValidator
from api_app.models import Producto


class ProductoSerializer(serializers.ModelSerializer):
    nombre = serializers.CharField(
        validators=[
            UniqueValidator(
                queryset=Producto.objects.all(),
                message='Ya existe un producto con este nombre.',
            )
        ]
    )

    class Meta:
        model = Producto
        fields = ['id', 'nombre', 'precio', 'stock']